import strawberry

from ....services.messages.schemas import MessageResponse
from ...context import AuthorizedAppInfo
from ...permissions.auth import IsAuthenticated
from ...permissions.chats import IsChatParticipant
from ...permissions.messages import CanReadMessage
from ...types.base import BasePaginationIn, default_pagination
from ...types.messages import Message, MessageFiltersIn, MessagesMeta
from ...types.messages.types import ChatHistoryMeta, ChatServiceMessage


@strawberry.type
class MessageQuery:
    @strawberry.field(permission_classes=[IsAuthenticated, IsChatParticipant])
    async def messages(
        self,
        info: AuthorizedAppInfo,
        filters: MessageFiltersIn,
        pagination: BasePaginationIn | None = None,
    ) -> MessagesMeta:
        return MessagesMeta(
            messages=[
                Message.from_schema(instance)
                for instance in await info.context.services.message_service.get_list(
                    pagination=(
                        pagination if pagination is not None else default_pagination
                    ).to_service_params(),
                    **filters.to_service_params(),
                )
            ],
            count=await info.context.services.message_service.count(
                **filters.to_service_params(),
            ),
        )

    @strawberry.field(permission_classes=[IsAuthenticated, CanReadMessage])
    async def message_position(
        self,
        info: AuthorizedAppInfo,
        message_id: int,
        include_service_messages: bool = False,
    ) -> int:
        return await info.context.services.message_service.get_position(
            message_id, include_service_messages
        )

    @strawberry.field(permission_classes=[IsAuthenticated, IsChatParticipant])
    async def chat_history(
        self,
        info: AuthorizedAppInfo,
        chat_id: int,
        pagination: BasePaginationIn | None = None,
    ) -> ChatHistoryMeta:
        items, count = await info.context.services.message_service.history(
            chat_id, (pagination or default_pagination).to_service_params()
        )
        return ChatHistoryMeta(
            items=[
                Message.from_schema(item)
                if isinstance(item, MessageResponse)
                else ChatServiceMessage.from_schema(item)
                for item in items
            ],
            count=count,
        )
