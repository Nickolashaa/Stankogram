from __future__ import annotations

from typing import TYPE_CHECKING, Any

from strawberry.permission import BasePermission

from ...enums.chats import ChatType
from ...services.exceptions import ObjectNotFound
from ..context import AuthorizedAppInfo

if TYPE_CHECKING:
    from ..types.chats import Chat


class IsChatAdmin(BasePermission):
    message = "User is not chat admin"

    async def has_permission(
        self, source: Any, info: AuthorizedAppInfo, **kwargs: Any
    ) -> bool:
        if info.context.current_user.is_admin:
            return True

        explicit_chat_id = kwargs.get("chat_id")
        chat_id: int = (
            explicit_chat_id
            if explicit_chat_id is not None
            else kwargs["input"].chat_id
        )

        link = await info.context.services.chat_participant_service.get_or_none(
            chat_id=chat_id, user_id=info.context.current_user.id
        )
        if link is None:
            return False

        return link.is_admin


class CanManageChatParticipants(IsChatAdmin):
    message = "User cannot manage chat participants"

    async def has_permission(
        self, source: Any, info: AuthorizedAppInfo, **kwargs: Any
    ) -> bool:
        if info.context.current_user.is_admin:
            return True

        explicit_chat_id = kwargs.get("chat_id")
        chat_id: int = (
            explicit_chat_id
            if explicit_chat_id is not None
            else kwargs["input"].chat_id
        )

        try:
            chat = await info.context.services.chat_service.get(chat_id)
        except ObjectNotFound:
            return False

        if chat.type == ChatType.UNIVERSITY:
            return False

        return await super().has_permission(source, info, **kwargs)


class CanChangeChatParticipants(BasePermission):
    message = "Chat participants cannot be changed"

    async def has_permission(
        self, source: Any, info: AuthorizedAppInfo, **kwargs: Any
    ) -> bool:
        explicit_chat_id = kwargs.get("chat_id")
        chat_id: int = (
            explicit_chat_id
            if explicit_chat_id is not None
            else kwargs["input"].chat_id
        )

        try:
            chat = await info.context.services.chat_service.get(chat_id)
        except ObjectNotFound:
            return False

        return chat.type != ChatType.UNIVERSITY


class IsChatParticipant(BasePermission):
    message = "User is not chat participant"

    async def has_permission(
        self, source: Chat | Any, info: AuthorizedAppInfo, **kwargs: Any
    ) -> bool:
        try:
            chat_id: int = kwargs["filters"].chat_id
        except KeyError:
            explicit_chat_id = kwargs.get("chat_id")
            chat_id: int = (
                explicit_chat_id if explicit_chat_id is not None else source.id
            )

        link = await info.context.services.chat_participant_service.get_or_none(
            chat_id=chat_id,
            user_id=info.context.current_user.id,
        )
        return link is not None
