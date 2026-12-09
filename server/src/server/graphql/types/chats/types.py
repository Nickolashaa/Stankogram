from datetime import datetime
from typing import Self

import strawberry

from ....services.auth import AuthService
from ....services.chats import ChatService
from ....services.chats.participants.schemas import ChatParticipantResponse
from ....services.chats.schemas import ChatResponse
from ...context import AppInfo, AuthorizedAppInfo
from ...permissions.chats import IsChatParticipant
from ..auth import IUser, User
from ..base import IBaseMeta, IBaseType
from ..messages import Message
from ..universities import UniversityGroup
from .enums import EChatType
from .interfaces import IChat


@strawberry.type
class ChatParticipant(IBaseType, IUser, IChat):
    is_admin: bool
    is_muted: bool
    last_read_at: datetime | None

    @classmethod
    def from_schema(cls, instance: ChatParticipantResponse) -> Self:
        return cls(
            id=instance.id,
            user_id=instance.user_id,
            chat_id=instance.chat_id,
            is_admin=instance.is_admin,
            is_muted=instance.is_muted,
            last_read_at=instance.last_read_at,
            created_at=instance.created_at,
            updated_at=instance.updated_at,
        )


@strawberry.type
class Chat(IBaseType):
    type: EChatType
    university_group_id: strawberry.Private[int | None]
    public_title: strawberry.Private[str | None]

    @strawberry.field
    async def university_group(self, info: AppInfo) -> UniversityGroup | None:
        if self.university_group_id is None:
            return None
        return await info.context.data_loaders.university_group_loader.load(
            self.university_group_id
        )

    async def _peer(self, info: AuthorizedAppInfo) -> User | None:
        loader = info.context.data_loaders.chat_participants_by_chat_id_loader
        links = await loader.load(self.id)
        participant_ids = [
            link.user_id
            for link in links
            if link.user_id != info.context.current_user.id
        ]
        if not participant_ids:
            return None

        return await info.context.data_loaders.user_loader.load(participant_ids[0])

    @strawberry.field
    async def title(self, info: AuthorizedAppInfo) -> str:
        if self.type != EChatType.PRIVATE:
            return self.public_title or "Неизвестное название чата"

        peer = await self._peer(info)
        if peer is None:
            return "Неизвестное название чата"

        return peer.full_name

    @strawberry.field
    async def avatar_url(self, info: AuthorizedAppInfo) -> str | None:
        if self.type != EChatType.PRIVATE:
            key = ChatService.avatar_key(self.id)
        else:
            peer = await self._peer(info)
            if peer is None:
                return None
            key = AuthService.avatar_key(peer.id)

        return info.context.services.storage_service.download_url(key)

    @strawberry.field
    async def participants(self, info: AppInfo) -> list[ChatParticipant]:
        loader = info.context.data_loaders.chat_participants_by_chat_id_loader
        links = await loader.load(self.id)
        return [ChatParticipant.from_schema(link) for link in links]

    @strawberry.field(permission_classes=[IsChatParticipant])
    async def last_message(self, info: AppInfo) -> Message | None:
        return await info.context.data_loaders.last_message_by_chat_id_loader.load(
            self.id
        )

    @classmethod
    def from_schema(cls, instance: ChatResponse) -> Self:
        return cls(
            id=instance.id,
            type=instance.type,
            university_group_id=instance.university_group_id,
            public_title=instance.title,
            created_at=instance.created_at,
            updated_at=instance.updated_at,
        )


@strawberry.type
class ChatsMeta(IBaseMeta):
    chats: list[Chat]
