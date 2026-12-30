from collections import Counter
from typing import Union, cast
from uuid import UUID

import jwt
import strawberry
from fastapi import UploadFile
from strawberry.file_uploads import Upload

from ....config import settings
from ....enums.chats import ChatType
from ....enums.events import EventType, ServiceKind
from ....enums.rate_limit import RateLimitScope
from ....services.attachments.schemas import AttachmentResponse
from ....services.attachments.service import AttachmentService
from ....services.auth import AuthService
from ....services.auth.schemas import JWTPayload
from ....services.auth.types import UserUpdateParams
from ....services.chats import ChatService
from ....services.chats.participants.schemas import ChatParticipantResponse
from ....services.events.schemas import ChatParticipantEventSchema
from ....services.exceptions import (
    InvalidInput,
    ObjectAlreadyExists,
    ObjectNotFound,
    TooManyRequests,
    Unauthorized,
)
from ....services.queues.schemas import QueueResponse
from ...context import AppInfo, AuthorizedAppInfo
from ...permissions.auth import IsAdmin, IsAuthenticated
from ...types.auth import (
    CreatedUser,
    JWTs,
    User,
    UserCredentialsIn,
    UserIn,
    UsersImportReport,
)
from ...types.errors import (
    InvalidInputError,
    ObjectAlreadyExistsError,
    ObjectNotFoundError,
    TooManyRequestsError,
    UnauthorizedError,
)
from ..queues.events import publish_queue_event


async def _publish_university_group_change(
    info: AuthorizedAppInfo,
    user_id: int,
    removed: ChatParticipantResponse | None,
    added: ChatParticipantResponse | None,
    queues: list[QueueResponse],
) -> None:
    services = info.context.services

    if removed is not None:
        peers = await services.chat_participant_service.get_list(
            chat_id=removed.chat_id
        )
        await services.event_service.publish(
            [user_id, *(peer.user_id for peer in peers)],
            ChatParticipantEventSchema(
                type=EventType.REMOVE_CHAT_PARTICIPANT,
                participant=removed,
            ),
        )

    if added is not None:
        peers = await services.chat_participant_service.get_list(chat_id=added.chat_id)
        await services.event_service.publish(
            [peer.user_id for peer in peers],
            ChatParticipantEventSchema(
                type=EventType.ADD_CHAT_PARTICIPANT,
                participant=added,
            ),
        )

    for queue in queues:
        await publish_queue_event(info, EventType.UPDATE_QUEUE, queue)


async def _update_user(
    info: AuthorizedAppInfo,
    id: int,
    params: UserUpdateParams,
    *,
    require_student: bool = False,
) -> User | ObjectAlreadyExistsError | ObjectNotFoundError | InvalidInputError:
    services = info.context.services
    try:
        (
            old_group_id,
            instance,
        ) = await services.auth_service.update_with_previous_group(
            id=id, require_student=require_student, **params
        )
        (
            removed,
            added,
        ) = await services.chat_participant_service.move_to_university_group(
            user_id=id,
            old_university_group_id=old_group_id,
            new_university_group_id=instance.university_group_id,
        )
        queues: list[QueueResponse] = []
        if old_group_id is not None and old_group_id != instance.university_group_id:
            queues = await services.queue_service.remove_user(
                user_id=id,
                university_group_id=old_group_id,
            )
        history = info.context.history()
        if removed:
            await history.record(
                removed.chat_id, ServiceKind.STUDENT_REMOVED, target_id=id
            )
        if added:
            await history.record(added.chat_id, ServiceKind.STUDENT_ADDED, target_id=id)
        for queue in queues:
            await history.queue(ServiceKind.QUEUE_LEFT, queue, target_id=id)
        await history.commit()
    except InvalidInput as e:
        await info.context.session.rollback()
        return InvalidInputError.from_service_exception(e)
    except ObjectAlreadyExists as e:
        await info.context.session.rollback()
        return ObjectAlreadyExistsError.from_service_exception(e)
    except ObjectNotFound as e:
        await info.context.session.rollback()
        return ObjectNotFoundError.from_service_exception(e)

    await _publish_university_group_change(info, id, removed, added, queues)

    return User.from_schema(instance)


async def _set_user_blocked(
    info: AuthorizedAppInfo,
    id: int,
    is_blocked: bool,
) -> User | ObjectNotFoundError:
    try:
        instance = await info.context.services.auth_service.update(
            id=id, is_blocked=is_blocked
        )
        await info.context.session.commit()
    except ObjectNotFound as e:
        await info.context.session.rollback()
        return ObjectNotFoundError.from_service_exception(e)

    return User.from_schema(instance)


@strawberry.type
class AuthMutation:
    @strawberry.mutation
    async def login(
        self,
        info: AppInfo,
        input: UserCredentialsIn,
    ) -> Union[JWTs, ObjectNotFoundError, UnauthorizedError, TooManyRequestsError]:
        email_key = input.email.strip().lower()
        ip_key = info.context.client_ip

        rate_limit_service = info.context.services.rate_limit_service

        for scope, key in (
            (RateLimitScope.LOGIN_IP, ip_key),
            (RateLimitScope.LOGIN_EMAIL, email_key),
        ):
            if await rate_limit_service.is_blocked(scope, key):
                return TooManyRequestsError.after_seconds(
                    await rate_limit_service.retry_after_seconds(scope, key)
                )

        try:
            user = await info.context.services.auth_service.login(
                **input.to_service_params()
            )
        except ObjectNotFound as e:
            await rate_limit_service.hit(RateLimitScope.LOGIN_IP, ip_key)
            await rate_limit_service.hit(RateLimitScope.LOGIN_EMAIL, email_key)
            return ObjectNotFoundError.from_service_exception(e)
        except Unauthorized as e:
            return UnauthorizedError.from_service_exception(e)

        await rate_limit_service.reset(RateLimitScope.LOGIN_EMAIL, email_key)

        tokens = info.context.services.auth_service.generate_jwts(
            id=user.id, is_admin=user.is_admin
        )

        info.context.response.set_cookie(
            key="refresh_token",
            value=tokens.refresh_token,
            httponly=True,
            secure=True,
            samesite="lax",
            path=settings.REFRESH_TOKEN_COOKIE_PATH,
            max_age=60 * 60 * 24 * settings.JWT_REFRESH_EXP_DAYS,
        )

        return JWTs.from_schema(tokens)

    @strawberry.mutation
    async def refresh(
        self,
        info: AppInfo,
    ) -> Union[JWTs, UnauthorizedError, ObjectNotFoundError]:
        if info.context.refresh_token is None:
            return ObjectNotFoundError(message="Refresh token not found")

        try:
            payload = JWTPayload.from_token(info.context.refresh_token)
        except jwt.ExpiredSignatureError:
            return UnauthorizedError(message="Expired token")
        except jwt.InvalidTokenError:
            return UnauthorizedError(message="Invalid token")

        if payload.type != "refresh":
            return UnauthorizedError(message="Invalid token type")

        info.context.response.delete_cookie(
            "refresh_token", path=settings.REFRESH_TOKEN_COOKIE_PATH
        )

        try:
            await info.context.services.auth_service.cancel_token(UUID(payload.jti))
            await info.context.session.commit()
        except ObjectAlreadyExists:
            await info.context.session.rollback()
            return UnauthorizedError(message="Token in blacklist")

        try:
            user = await info.context.services.auth_service.get(payload.id)
        except ObjectNotFound as e:
            return ObjectNotFoundError.from_service_exception(e)

        if user.is_blocked:
            return UnauthorizedError(message="User is blocked")

        tokens = info.context.services.auth_service.generate_jwts(
            id=user.id, is_admin=user.is_admin
        )

        info.context.response.set_cookie(
            key="refresh_token",
            value=tokens.refresh_token,
            httponly=True,
            secure=True,
            samesite="lax",
            path=settings.REFRESH_TOKEN_COOKIE_PATH,
            max_age=60 * 60 * 24 * settings.JWT_REFRESH_EXP_DAYS,
        )

        return JWTs.from_schema(tokens)

    @strawberry.mutation
    async def logout(
        self,
        info: AppInfo,
    ) -> None:
        if info.context.refresh_token is None:
            return

        info.context.response.delete_cookie(
            "refresh_token", path=settings.REFRESH_TOKEN_COOKIE_PATH
        )

        try:
            payload = JWTPayload.from_token(info.context.refresh_token)
            await info.context.services.auth_service.cancel_token(UUID(payload.jti))
            await info.context.session.commit()
        except Exception:
            await info.context.session.rollback()

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsAdmin])
    async def user_create(
        self,
        info: AuthorizedAppInfo,
        input: UserIn,
    ) -> (
        CreatedUser | ObjectAlreadyExistsError | ObjectNotFoundError | InvalidInputError
    ):
        services = info.context.services
        try:
            instance = await services.auth_service.create(
                **input.to_create_service_params()
            )
            _, added = await services.chat_participant_service.move_to_university_group(
                user_id=instance.user.id,
                old_university_group_id=None,
                new_university_group_id=instance.user.university_group_id,
            )
            history = info.context.history()
            if added:
                await history.record(
                    added.chat_id, ServiceKind.STUDENT_ADDED, target_id=added.user_id
                )
            await history.commit()
        except InvalidInput as e:
            await info.context.session.rollback()
            return InvalidInputError.from_service_exception(e)
        except ObjectAlreadyExists as e:
            await info.context.session.rollback()
            return ObjectAlreadyExistsError.from_service_exception(e)
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)

        await _publish_university_group_change(info, instance.user.id, None, added, [])

        return CreatedUser.from_schema(instance)

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsAdmin])
    async def users_import(
        self,
        info: AuthorizedAppInfo,
        file: Upload,
    ) -> UsersImportReport | InvalidInputError:
        try:
            report = await info.context.services.auth_service.import_users(
                content=await cast(UploadFile, file).read(),
            )
        except InvalidInput as e:
            return InvalidInputError.from_service_exception(e)

        services = info.context.services
        added: list[ChatParticipantResponse] = []
        for user in report.users:
            (
                _,
                participant,
            ) = await services.chat_participant_service.move_to_university_group(
                user_id=user.id,
                old_university_group_id=None,
                new_university_group_id=user.university_group_id,
            )
            if participant is not None:
                added.append(participant)
        history = info.context.history()
        counts = Counter(link.chat_id for link in added)
        for chat_id, count in counts.items():
            await history.record(chat_id, ServiceKind.MEMBERS_IMPORTED, amount=count)
        await history.commit()

        for participant in added:
            await _publish_university_group_change(
                info, participant.user_id, None, participant, []
            )

        return UsersImportReport.from_schema(report)

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsAdmin])
    async def user_update(
        self,
        info: AuthorizedAppInfo,
        id: int,
        input: UserIn,
    ) -> User | ObjectAlreadyExistsError | ObjectNotFoundError | InvalidInputError:
        return await _update_user(info, id, input.to_update_service_params())

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsAdmin])
    async def student_group_update(
        self,
        info: AuthorizedAppInfo,
        user_id: int,
        group_id: int | None = strawberry.UNSET,
    ) -> User | ObjectAlreadyExistsError | ObjectNotFoundError | InvalidInputError:
        if group_id is strawberry.UNSET:
            return InvalidInputError(
                message="Укажите группу или передайте null для снятия группы"
            )
        return await _update_user(
            info, user_id, {"university_group_id": group_id}, require_student=True
        )

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsAdmin])
    async def user_delete(
        self,
        info: AuthorizedAppInfo,
        id: int,
    ) -> None:
        services = info.context.services

        links = await services.chat_participant_service.get_list(user_id=id)

        recipient_ids: dict[int, list[int]] = {}
        orphaned: dict[int, AttachmentResponse] = {}
        orphaned_chat_ids: list[int] = []

        for link in links:
            peers = await services.chat_participant_service.get_list(
                chat_id=link.chat_id,
                exclude_user_ids=[id],
            )
            recipient_ids[link.chat_id] = [peer.user_id for peer in peers]

            chat = await services.chat_service.get(link.chat_id)
            if chat.type == ChatType.PRIVATE or (
                chat.type == ChatType.PUBLIC and not peers
            ):
                orphaned_chat_ids.append(link.chat_id)
                orphaned.update(
                    {
                        attachment.id: attachment
                        for attachment in await services.attachment_service.get_list(
                            chat_id=link.chat_id
                        )
                    }
                )

        orphaned.update(
            {
                attachment.id: attachment
                for attachment in await services.attachment_service.get_list(user_id=id)
            }
        )

        queues = await services.queue_service.remove_user(user_id=id)
        history = info.context.history()
        for queue in queues:
            await history.queue(ServiceKind.QUEUE_LEFT, queue, target_id=id)
        for link in links:
            if link.chat_id not in orphaned_chat_ids:
                await history.record(
                    link.chat_id, ServiceKind.ACCOUNT_DELETED, target_id=id
                )
        transfers = await services.chat_participant_service.purge_user(id)
        for transfer in transfers:
            await history.record(
                transfer.chat_id,
                ServiceKind.ADMIN_TRANSFERRED,
                target_id=transfer.user_id,
            )
        await services.auth_service.delete(id)
        await history.commit()

        for queue in queues:
            await publish_queue_event(info, EventType.UPDATE_QUEUE, queue)

        await services.storage_service.delete(
            AttachmentService.object_keys(list(orphaned.values()))
            + [AuthService.avatar_key(id)]
            + [ChatService.avatar_key(chat_id) for chat_id in orphaned_chat_ids]
        )

        for link in links:
            await services.event_service.publish(
                recipient_ids[link.chat_id],
                ChatParticipantEventSchema(
                    type=EventType.REMOVE_CHAT_PARTICIPANT,
                    participant=link,
                ),
            )

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsAdmin])
    async def user_reset_password(
        self,
        info: AuthorizedAppInfo,
        id: int,
    ) -> CreatedUser | ObjectNotFoundError:
        try:
            instance = await info.context.services.auth_service.reset_password(id)
            await info.context.session.commit()
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)

        return CreatedUser.from_schema(instance)

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsAdmin])
    async def user_block(
        self,
        info: AuthorizedAppInfo,
        id: int,
    ) -> User | ObjectNotFoundError | InvalidInputError:
        if id == info.context.current_user.id:
            return InvalidInputError(message="Нельзя заблокировать самого себя")

        return await _set_user_blocked(info, id, True)

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsAdmin])
    async def user_unblock(
        self,
        info: AuthorizedAppInfo,
        id: int,
    ) -> User | ObjectNotFoundError | InvalidInputError:
        return await _set_user_blocked(info, id, False)

    @strawberry.mutation(permission_classes=[IsAuthenticated])
    async def user_avatar_update(
        self,
        info: AuthorizedAppInfo,
        file: Upload,
    ) -> User | InvalidInputError:
        services = info.context.services
        current_user = info.context.current_user

        content = await cast(UploadFile, file).read(settings.AVATAR_MAX_SIZE + 1)

        try:
            AuthService.validate_avatar(content)
        except InvalidInput as e:
            return InvalidInputError.from_service_exception(e)

        await services.storage_service.upload(
            AuthService.avatar_key(current_user.id), content, "image/jpeg"
        )

        return User.from_schema(current_user)

    @strawberry.mutation(permission_classes=[IsAuthenticated])
    async def user_avatar_delete(
        self,
        info: AuthorizedAppInfo,
    ) -> User:
        services = info.context.services
        current_user = info.context.current_user

        await services.storage_service.delete([AuthService.avatar_key(current_user.id)])

        return User.from_schema(current_user)

    @strawberry.mutation
    async def user_reset_password_request(
        self, info: AppInfo, email: str
    ) -> None | TooManyRequestsError:
        ip_key = info.context.client_ip

        rate_limit_service = info.context.services.rate_limit_service

        if await rate_limit_service.is_blocked(
            RateLimitScope.PASSWORD_RESET_REQUEST, ip_key
        ):
            return TooManyRequestsError.after_seconds(
                await rate_limit_service.retry_after_seconds(
                    RateLimitScope.PASSWORD_RESET_REQUEST, ip_key
                )
            )

        await rate_limit_service.hit(RateLimitScope.PASSWORD_RESET_REQUEST, ip_key)

        try:
            await info.context.services.auth_service.reset_password_request(
                email=email,
                codes=info.context.services.password_reset_service,
            )
            await info.context.session.commit()
        except TooManyRequests as e:
            await info.context.session.rollback()
            return TooManyRequestsError.from_service_exception(e)

    @strawberry.mutation
    async def user_reset_password_confirm(
        self,
        info: AppInfo,
        id: int,
        code: str,
    ) -> None | ObjectNotFoundError | TooManyRequestsError:
        ip_key = info.context.client_ip

        rate_limit_service = info.context.services.rate_limit_service

        if await rate_limit_service.is_blocked(
            RateLimitScope.PASSWORD_RESET_CONFIRM, ip_key
        ):
            return TooManyRequestsError.after_seconds(
                await rate_limit_service.retry_after_seconds(
                    RateLimitScope.PASSWORD_RESET_CONFIRM, ip_key
                )
            )

        await rate_limit_service.hit(RateLimitScope.PASSWORD_RESET_CONFIRM, ip_key)

        try:
            await info.context.services.auth_service.reset_password_confirm(
                id=id,
                code=code,
                codes=info.context.services.password_reset_service,
            )
            await info.context.session.commit()
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)
