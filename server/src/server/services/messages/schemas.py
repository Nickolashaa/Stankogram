from datetime import datetime
from typing import Self

from cryptography.fernet import Fernet

from ...database.models.messages import ChatServiceMessage, Message
from ...enums.events import ServiceKind
from ..base import BaseResponse, Schema


class MessageResponse(BaseResponse):
    chat_id: int
    user_id: int
    text: str
    pinned_at: datetime | None = None
    reply_to_message_id: int | None

    @classmethod
    def from_ORM(cls, instance: Message, fernet: Fernet) -> Self:
        return cls(
            id=instance.id,
            pinned_at=instance.pinned_at,
            chat_id=instance.chat_id,
            user_id=instance.user_id,
            text=fernet.decrypt(instance.encrypted_text.encode()).decode(),
            reply_to_message_id=instance.reply_to_message_id,
            created_at=instance.created_at,
            updated_at=instance.updated_at,
        )


class ServiceData(Schema):
    actor: str
    target: str | None = None
    target_id: int | None = None
    title: str | None = None
    previous_title: str | None = None
    amount: int | None = None
    from_position: int | None = None
    to_position: int | None = None


class ServiceMessageResponse(Schema):
    id: int
    chat_id: int
    created_at: datetime
    kind: ServiceKind
    message_id: int | None
    queue_id: int | None
    roll_call_id: int | None
    data: ServiceData

    @classmethod
    def from_ORM(cls, instance: ChatServiceMessage, fernet: Fernet) -> Self:
        return cls(
            # Disjoint public IDs prevent an event ID from addressing a real message.
            id=-instance.id,
            chat_id=instance.chat_id,
            created_at=instance.created_at,
            kind=ServiceKind(instance.kind),
            message_id=instance.message_id,
            queue_id=instance.queue_id,
            roll_call_id=instance.roll_call_id,
            data=ServiceData.model_validate_json(
                fernet.decrypt(instance.encrypted_data)
            ),
        )
