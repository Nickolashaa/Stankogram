from collections.abc import Sequence
from datetime import UTC, datetime
from typing import cast

import strawberry
from fastapi import UploadFile
from strawberry.file_uploads import Upload

from ....config import settings
from ....enums.chats import ChatType
from ....enums.events import EventType, ServiceKind
from ....services.attachments.schemas import AttachmentResponse
from ....services.attachments.service import AttachmentService
from ....services.auth import AuthService
from ....services.chats import ChatService
from ....services.chats.participants.schemas import ChatParticipantResponse
from ....services.events.schemas import ChatParticipantEventSchema
from ....services.exceptions import InvalidInput, ObjectAlreadyExists, ObjectNotFound
from ...context import AuthorizedAppInfo
from ...permissions.auth import IsAdmin, IsAuthenticated
from ...permissions.chats import (
    CanChangeChatParticipants,
    CanManageChatParticipants,
    IsChatAdmin,
    IsChatParticipant,
)
from ...types.chats import (
    Chat,
    ChatParticipant,
    ChatParticipantIn,
    ChatUpdateIn,
    PrivateChatIn,
    PublicChatIn,
    UniversityChatIn,
)
from ...types.errors import (
    InvalidInputError,
    ObjectAlreadyExistsError,
    ObjectNotFoundError,
)


async def _participant_ids(info: AuthorizedAppInfo, chat_id: int) -> list[int]:
    participants = await info.context.services.chat_participant_service.get_list(
        chat_id=chat_id
    )
    return [participant.user_id for participant in participants]


async def _delete_chat_objects(
    info: AuthorizedAppInfo,
    chat_id: int,
    attachments: Sequence[AttachmentResponse],
) -> None:
    await info.context.services.storage_service.delete(
        AttachmentService.object_keys(attachments) + [ChatService.avatar_key(chat_id)]
    )


@strawberry.type
class ChatMutation:
    @strawberry.mutation(permission_classes=[IsAuthenticated])
    async def create_private_chat(
        self,
        info: AuthorizedAppInfo,
        input: PrivateChatIn,
    ) -> Chat | InvalidInputError | ObjectNotFoundError | ObjectAlreadyExistsError:
        try:
            already_exists = await info.context.services.chat_participant_service.is_private_chat_exists(  # noqa: E501
                first_user_id=info.context.current_user.id,
                second_user_id=input.participant_id,
            )
            if already_exists:
                raise ObjectAlreadyExists("Private chat with this user already exists")

            instance = await info.context.services.chat_service.create(
                **input.to_service_params()
            )
            await info.context.services.chat_participant_service.create(
                chat_id=instance.id,
                user_id=info.context.current_user.id,
            )
            participant = await info.context.services.chat_participant_service.create(
                chat_id=instance.id,
                user_id=input.participant_id,
            )
            await info.context.session.commit()

            await info.context.services.event_service.publish(
                [participant.user_id],
                ChatParticipantEventSchema(
                    type=EventType.ADD_CHAT_PARTICIPANT,
                    participant=participant,
                ),
            )

            return Chat.from_schema(instance)
        except InvalidInput as e:
            await info.context.session.rollback()
            return InvalidInputError.from_service_exception(e)
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)
        except ObjectAlreadyExists as e:
            await info.context.session.rollback()
            return ObjectAlreadyExistsError.from_service_exception(e)

    @strawberry.mutation(permission_classes=[IsAuthenticated])
    async def create_public_chat(
        self,
        info: AuthorizedAppInfo,
        input: PublicChatIn,
    ) -> Chat | InvalidInputError | ObjectNotFoundError | ObjectAlreadyExistsError:
        try:
            instance = await info.context.services.chat_service.create(
                **input.to_service_params()
            )
            await info.context.services.chat_participant_service.create(
                chat_id=instance.id,
                user_id=info.context.current_user.id,
                is_admin=True,
            )
            participants: list[ChatParticipantResponse] = []
            if input.participant_ids is not None and len(input.participant_ids) > 0:
                for participant_id in input.participant_ids:
                    participants.append(
                        await info.context.services.chat_participant_service.create(
                            chat_id=instance.id,
                            user_id=participant_id,
                        )
                    )
            history = info.context.history()
            await history.record(
                instance.id, ServiceKind.CHAT_CREATED, title=instance.title
            )
            for participant in participants:
                await history.record(
                    instance.id, ServiceKind.MEMBER_ADDED, target_id=participant.user_id
                )
            await history.commit()

            for participant in participants:
                await info.context.services.event_service.publish(
                    [participant.user_id],
                    ChatParticipantEventSchema(
                        type=EventType.ADD_CHAT_PARTICIPANT,
                        participant=participant,
                    ),
                )

            return Chat.from_schema(instance)
        except InvalidInput as e:
            await info.context.session.rollback()
            return InvalidInputError.from_service_exception(e)
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)
        except ObjectAlreadyExists as e:
            await info.context.session.rollback()
            return ObjectAlreadyExistsError.from_service_exception(e)

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsAdmin])
    async def create_university_chat(
        self,
        info: AuthorizedAppInfo,
        input: UniversityChatIn,
    ) -> Chat | InvalidInputError | ObjectNotFoundError | ObjectAlreadyExistsError:
        try:
            group = await info.context.services.university_group_service.create(
                input.university_group_title
            )
            instance = await info.context.services.chat_service.create(
                type=ChatType.UNIVERSITY,
                title=input.title,
                university_group_id=group.id,
            )
            history = info.context.history()
            await history.record(
                instance.id, ServiceKind.CHAT_CREATED, title=instance.title
            )
            await history.commit()

            return Chat.from_schema(instance)
        except InvalidInput as e:
            await info.context.session.rollback()
            return InvalidInputError.from_service_exception(e)
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)
        except ObjectAlreadyExists as e:
            await info.context.session.rollback()
            return ObjectAlreadyExistsError.from_service_exception(e)

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsAdmin])
    async def delete_chat(
        self,
        info: AuthorizedAppInfo,
        chat_id: int,
    ) -> Chat | InvalidInputError | ObjectNotFoundError:
        services = info.context.services

        try:
            instance = await services.chat_service.get(chat_id)
        except ObjectNotFound as e:
            return ObjectNotFoundError.from_service_exception(e)

        if instance.type == ChatType.PRIVATE:
            return InvalidInputError(message="Private chat cannot be deleted")

        participants = await services.chat_participant_service.get_list(chat_id=chat_id)
        attachments = await services.attachment_service.get_list(chat_id=chat_id)

        try:
            if instance.university_group_id is not None:
                await services.university_group_service.delete(
                    instance.university_group_id
                )
            else:
                await services.chat_service.delete(chat_id)
            await info.context.session.commit()
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)

        await _delete_chat_objects(info, chat_id, attachments)

        for participant in participants:
            await services.event_service.publish(
                [participant.user_id],
                ChatParticipantEventSchema(
                    type=EventType.REMOVE_CHAT_PARTICIPANT,
                    participant=participant,
                ),
            )

        return Chat.from_schema(instance)

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsChatAdmin])
    async def update_chat(
        self,
        info: AuthorizedAppInfo,
        chat_id: int,
        input: ChatUpdateIn,
    ) -> Chat | InvalidInputError | ObjectNotFoundError:
        try:
            previous = await info.context.services.chat_service.get(chat_id, lock=True)
            instance = await info.context.services.chat_service.update(
                id=chat_id, **input.to_service_params()
            )
            history = info.context.history()
            if previous.title != instance.title:
                await history.record(
                    chat_id,
                    ServiceKind.CHAT_RENAMED,
                    title=instance.title,
                    previous_title=previous.title,
                )
            await history.commit()
            return Chat.from_schema(instance)
        except InvalidInput as e:
            await info.context.session.rollback()
            return InvalidInputError.from_service_exception(e)
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsChatAdmin])
    async def chat_avatar_update(
        self,
        info: AuthorizedAppInfo,
        chat_id: int,
        file: Upload,
    ) -> Chat | InvalidInputError | ObjectNotFoundError:
        try:
            instance = await info.context.services.chat_service.get(chat_id, lock=True)
        except ObjectNotFound as e:
            return ObjectNotFoundError.from_service_exception(e)

        if instance.type == ChatType.PRIVATE:
            return InvalidInputError(message="Private chat avatar cannot be changed")

        content = await cast(UploadFile, file).read(settings.AVATAR_MAX_SIZE + 1)

        try:
            AuthService.validate_avatar(content)
        except InvalidInput as e:
            return InvalidInputError.from_service_exception(e)

        if await info.context.services.storage_service.change_avatar(
            ChatService.avatar_key(chat_id), content
        ):
            history = info.context.history()
            await history.record(chat_id, ServiceKind.AVATAR_CHANGED)
            await history.commit()

        return Chat.from_schema(instance)

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsChatAdmin])
    async def chat_avatar_delete(
        self,
        info: AuthorizedAppInfo,
        chat_id: int,
    ) -> Chat | InvalidInputError | ObjectNotFoundError:
        try:
            instance = await info.context.services.chat_service.get(chat_id, lock=True)
        except ObjectNotFound as e:
            return ObjectNotFoundError.from_service_exception(e)

        if instance.type == ChatType.PRIVATE:
            return InvalidInputError(message="Private chat avatar cannot be changed")

        if await info.context.services.storage_service.change_avatar(
            ChatService.avatar_key(chat_id), None
        ):
            history = info.context.history()
            await history.record(chat_id, ServiceKind.AVATAR_DELETED)
            await history.commit()

        return Chat.from_schema(instance)

    @strawberry.mutation(
        permission_classes=[
            IsAuthenticated,
            CanChangeChatParticipants,
            CanManageChatParticipants,
        ]
    )
    async def add_participant_to_chat(
        self,
        info: AuthorizedAppInfo,
        input: ChatParticipantIn,
    ) -> (
        ChatParticipant
        | ObjectNotFoundError
        | ObjectAlreadyExistsError
        | InvalidInputError
    ):
        try:
            instance = await info.context.services.chat_participant_service.create(
                **input.to_create_service_params(),
            )
            history = info.context.history()
            await history.record(
                instance.chat_id, ServiceKind.MEMBER_ADDED, target_id=instance.user_id
            )
            await history.permissions(instance)
            await history.commit()

            await info.context.services.event_service.publish(
                await _participant_ids(info, instance.chat_id),
                ChatParticipantEventSchema(
                    type=EventType.ADD_CHAT_PARTICIPANT,
                    participant=instance,
                ),
            )
        except InvalidInput as e:
            await info.context.session.rollback()
            return InvalidInputError.from_service_exception(e)
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)
        except ObjectAlreadyExists as e:
            await info.context.session.rollback()
            return ObjectAlreadyExistsError.from_service_exception(e)

        return ChatParticipant.from_schema(instance)

    @strawberry.mutation(
        permission_classes=[
            IsAuthenticated,
            CanChangeChatParticipants,
            CanManageChatParticipants,
        ]
    )
    async def remove_participant_from_chat(
        self,
        info: AuthorizedAppInfo,
        chat_id: int,
        user_id: int,
    ) -> None:
        instance = await info.context.services.chat_participant_service.get_or_none(
            chat_id=chat_id,
            user_id=user_id,
            lock=True,
        )
        recipient_ids = await _participant_ids(info, chat_id)

        await info.context.services.chat_participant_service.delete(
            chat_id=chat_id,
            user_id=user_id,
        )
        history = info.context.history()
        if instance is not None:
            await history.record(chat_id, ServiceKind.MEMBER_REMOVED, target_id=user_id)
        await history.commit()

        if instance is not None:
            await info.context.services.event_service.publish(
                recipient_ids,
                ChatParticipantEventSchema(
                    type=EventType.REMOVE_CHAT_PARTICIPANT,
                    participant=instance,
                ),
            )

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsChatParticipant])
    async def leave_chat(
        self,
        info: AuthorizedAppInfo,
        chat_id: int,
    ) -> Chat | InvalidInputError | ObjectNotFoundError:
        try:
            instance = await info.context.services.chat_service.get(chat_id)
            participant = (
                await info.context.services.chat_participant_service.get_or_none(
                    chat_id=chat_id,
                    user_id=info.context.current_user.id,
                )
            )
            recipient_ids = [
                user_id
                for user_id in await _participant_ids(info, chat_id)
                if user_id != info.context.current_user.id
            ]

            attachments = await info.context.services.attachment_service.get_list(
                chat_id=chat_id
            )

            transfer = await info.context.services.chat_participant_service.leave(
                chat_id=chat_id,
                user_id=info.context.current_user.id,
            )
            participants_count = (
                await info.context.services.chat_participant_service.count(
                    chat_id=chat_id
                )
            )
            if participants_count == 0:
                await info.context.services.chat_service.delete(chat_id)
            history = info.context.history()
            if participants_count:
                await history.record(chat_id, ServiceKind.MEMBER_LEFT)
                if transfer:
                    await history.record(
                        chat_id,
                        ServiceKind.ADMIN_TRANSFERRED,
                        target_id=transfer.user_id,
                    )
            await history.commit()

            if participants_count == 0:
                await _delete_chat_objects(info, chat_id, attachments)

            if participant is not None:
                await info.context.services.event_service.publish(
                    recipient_ids,
                    ChatParticipantEventSchema(
                        type=EventType.REMOVE_CHAT_PARTICIPANT,
                        participant=participant,
                    ),
                )

            return Chat.from_schema(instance)
        except InvalidInput as e:
            await info.context.session.rollback()
            return InvalidInputError.from_service_exception(e)
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)

    @strawberry.mutation(
        permission_classes=[IsAuthenticated, CanManageChatParticipants]
    )
    async def update_chat_participant_permissions(
        self,
        info: AuthorizedAppInfo,
        input: ChatParticipantIn,
    ) -> ChatParticipant | ObjectNotFoundError:
        try:
            previous = await info.context.services.chat_participant_service.get_or_none(
                chat_id=input.chat_id, user_id=input.user_id, lock=True
            )
            instance = await info.context.services.chat_participant_service.update(
                **input.to_create_service_params()
            )
            history = info.context.history()
            await history.permissions(instance, previous)
            await history.commit()
            return ChatParticipant.from_schema(instance)
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsChatParticipant])
    async def mark_chat_read(
        self,
        info: AuthorizedAppInfo,
        chat_id: int,
    ) -> ChatParticipant | ObjectNotFoundError:
        try:
            instance = await info.context.services.chat_participant_service.update(
                chat_id=chat_id,
                user_id=info.context.current_user.id,
                last_read_at=datetime.now(UTC),
            )
            await info.context.session.commit()
            return ChatParticipant.from_schema(instance)
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)
