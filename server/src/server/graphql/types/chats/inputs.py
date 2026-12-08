import strawberry

from ....enums.chats import ChatType
from ....services.chats.participants.types import (
    ChatParticipantCreateParams,
    ChatParticipantGetListFilters,
)
from ....services.chats.types import (
    ChatCreateParams,
    ChatFiltersParams,
    ChatUpdateParams,
)
from .enums import EChatType


@strawberry.input
class ChatFiltersIn:
    type: strawberry.Maybe[EChatType]
    types: strawberry.Maybe[list[EChatType]]
    search_query: strawberry.Maybe[str]

    def to_service_params(self) -> ChatFiltersParams:
        params: ChatFiltersParams = {}

        if self.type is not None:
            params["type"] = self.type.value

        if self.types is not None:
            params["types"] = self.types.value

        if self.search_query is not None:
            params["search_query"] = self.search_query.value

        return params


@strawberry.input
class ChatParticipantFiltersIn:
    user_id: strawberry.Maybe[int]
    chat_id: strawberry.Maybe[int]

    def to_service_params(self) -> ChatParticipantGetListFilters:
        params: ChatParticipantGetListFilters = {}

        if self.user_id is not None:
            params["user_id"] = self.user_id.value

        if self.chat_id is not None:
            params["chat_id"] = self.chat_id.value

        return params


@strawberry.input
class PublicChatIn:
    title: str
    participant_ids: list[int] | None

    def to_service_params(self) -> ChatCreateParams:
        return ChatCreateParams(
            type=ChatType.PUBLIC,
            title=self.title,
        )


@strawberry.input
class UniversityChatIn:
    title: str
    university_group_name: str
    participant_ids: list[int] | None

    def to_service_params(self) -> ChatCreateParams:
        return ChatCreateParams(
            type=ChatType.UNIVERSITY,
            title=self.title,
            university_group_name=self.university_group_name,
        )


@strawberry.input
class PrivateChatIn:
    participant_id: int

    def to_service_params(self) -> ChatCreateParams:
        return ChatCreateParams(
            type=ChatType.PRIVATE,
            title=None,
        )


@strawberry.input
class ChatUpdateIn:
    title: str

    def to_service_params(self) -> ChatUpdateParams:
        return ChatUpdateParams(title=self.title)


@strawberry.input
class ChatParticipantIn:
    chat_id: int
    user_id: int
    is_admin: bool
    is_muted: bool

    def to_create_service_params(self) -> ChatParticipantCreateParams:
        return ChatParticipantCreateParams(
            chat_id=self.chat_id,
            user_id=self.user_id,
            is_admin=self.is_admin,
            is_muted=self.is_muted,
        )
