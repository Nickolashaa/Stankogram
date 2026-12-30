from datetime import datetime
from typing import Annotated, Self

import strawberry

from ....enums.events import ServiceKind
from ....services.messages.schemas import MessageResponse, ServiceMessageResponse
from ...context import AppInfo
from ..attachments import Attachment
from ..auth import IUser
from ..base import IBaseMeta, IBaseType
from ..chats import IChat
from ..roll_calls import RollCall


@strawberry.type
class Message(IBaseType, IUser, IChat):
    text: str
    pinned_at: datetime | None
    reply_to_message_id: strawberry.Private[int | None]

    @strawberry.field
    async def reply_to(self, info: AppInfo) -> "Message | None":
        if self.reply_to_message_id is None:
            return None

        return await info.context.data_loaders.message_loader.load(
            self.reply_to_message_id
        )

    @strawberry.field
    async def attachments(self, info: AppInfo) -> list[Attachment]:
        return await info.context.data_loaders.attachments_by_message_id_loader.load(
            self.id
        )

    @strawberry.field
    async def roll_call(self, info: AppInfo) -> RollCall | None:
        return await info.context.data_loaders.roll_call_by_message_id_loader.load(
            self.id
        )

    @classmethod
    def from_schema(cls, instance: MessageResponse) -> Self:
        return cls(
            id=instance.id,
            user_id=instance.user_id,
            chat_id=instance.chat_id,
            text=instance.text,
            pinned_at=instance.pinned_at,
            reply_to_message_id=instance.reply_to_message_id,
            created_at=instance.created_at,
            updated_at=instance.updated_at,
        )


@strawberry.type
class MessagesMeta(IBaseMeta):
    messages: list[Message]


EServiceKind = strawberry.enum(ServiceKind, name="EServiceKind")


@strawberry.type
class ChatServiceMessage:
    id: int
    chat_id: int
    created_at: datetime
    kind: EServiceKind
    message_id: int | None
    queue_id: int | None
    roll_call_id: int | None
    actor: str
    target: str | None
    target_id: int | None
    title: str | None
    previous_title: str | None
    amount: int | None
    from_position: int | None
    to_position: int | None

    @classmethod
    def from_schema(cls, instance: ServiceMessageResponse) -> Self:
        return cls(
            **instance.model_dump(exclude={"data"}), **instance.data.model_dump()
        )


HistoryItem = Annotated[Message | ChatServiceMessage, strawberry.union("HistoryItem")]


@strawberry.type
class ChatHistoryMeta(IBaseMeta):
    items: list[HistoryItem]
