from datetime import datetime

import strawberry

from ....services.messages.types import MessageGetListFilters, MessageUpdateParams


@strawberry.input
class MessageFiltersIn:
    pinned_only: bool = False
    chat_id: int

    def to_service_params(self) -> MessageGetListFilters:
        return MessageGetListFilters(chat_id=self.chat_id, pinned_only=self.pinned_only)


@strawberry.input
class MessageIn:
    chat_id: int
    text: str
    mentioned_user_ids: list[int]
    attachment_ids: list[int] = strawberry.field(default_factory=list)
    reply_to_message_id: int | None = None
    roll_call_deadline: datetime | None = None


@strawberry.input
class MessageUpdateIn:
    text: str
    mentioned_user_ids: list[int]

    def to_service_params(self) -> MessageUpdateParams:
        return MessageUpdateParams(text=self.text)
