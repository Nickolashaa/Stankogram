from typing import NotRequired, Required, Sequence, TypedDict


class MessageGetListFilters(TypedDict):
    pinned_only: NotRequired[bool]
    chat_id: NotRequired[int]
    chat_ids: NotRequired[list[int]]
    ids: NotRequired[Sequence[int]]


class MessageCreateParams(TypedDict):
    chat_id: Required[int]
    user_id: Required[int]
    text: Required[str]
    reply_to_message_id: NotRequired[int | None]


class MessageUpdateParams(TypedDict):
    text: Required[str]
