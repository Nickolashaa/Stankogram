from typing import Unpack

from sqlalchemy import Select, delete, func, insert, or_, select, update
from sqlalchemy.exc import IntegrityError

from ...database.models.auth import User
from ...database.models.chats import Chat, ChatParticipant
from ...database.models.messages import Message
from ...enums.chats import ChatType
from ..base import BasePagination, BaseService
from ..exceptions import InvalidInput, ObjectAlreadyExists, ObjectNotFound
from .schemas import ChatResponse
from .types import ChatCreateParams, ChatGetListFilters, ChatUpdateParams


class ChatService(BaseService):
    @staticmethod
    def avatar_key(chat_id: int) -> str:
        return f"chats/{chat_id}/avatar.jpg"

    async def create(self, **values: Unpack[ChatCreateParams]) -> ChatResponse:
        if values.get("type") == ChatType.PRIVATE and values.get("title") is not None:
            raise InvalidInput("Private chat cannot have title")

        if values.get("type") == ChatType.PUBLIC and values.get("title") is None:
            raise InvalidInput("Public chat must have title")

        if values.get("type") == ChatType.UNIVERSITY and values.get("title") is None:
            raise InvalidInput("University chat must have title")

        has_group = values.get("university_group_name") is not None
        if (values.get("type") == ChatType.UNIVERSITY) != has_group:
            raise InvalidInput(
                "University group name must be set only for university chat"
            )

        stmt = insert(Chat).values(**values).returning(Chat)

        try:
            res = await self._execute(stmt)
        except IntegrityError as e:
            if "uq_chats_university_group_name" in str(e.orig):
                raise ObjectAlreadyExists(
                    f"University group {values.get('university_group_name')} "
                    "already exists"
                )
            raise
        instance = res.scalar_one()

        return ChatResponse.model_validate(instance)

    async def get(
        self,
        id: int,
    ) -> ChatResponse:
        stmt = select(Chat).where(Chat.id == id)

        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            raise ObjectNotFound(f"Chat with id {id} not found")

        return ChatResponse.model_validate(instance)

    async def update(
        self,
        id: int,
        **values: Unpack[ChatUpdateParams],
    ) -> ChatResponse:
        chat = await self.get(id)
        if chat.type == ChatType.PRIVATE:
            raise InvalidInput("Private chat cannot have title")

        stmt = update(Chat).where(Chat.id == id).values(**values).returning(Chat)

        res = await self._execute(stmt)
        instance = res.scalar_one()

        return ChatResponse.model_validate(instance)

    async def set_university_group_name(
        self,
        id: int,
        university_group_name: str,
    ) -> ChatResponse:
        chat = await self.get(id)
        if chat.type != ChatType.UNIVERSITY:
            raise InvalidInput("Only university chat has group name")

        stmt = (
            update(Chat)
            .where(Chat.id == id)
            .values(university_group_name=university_group_name)
            .returning(Chat)
        )

        try:
            res = await self._execute(stmt)
        except IntegrityError as e:
            if "uq_chats_university_group_name" in str(e.orig):
                raise ObjectAlreadyExists(
                    f"University group {university_group_name} already exists"
                )
            raise

        instance = res.scalar_one()

        return ChatResponse.model_validate(instance)

    async def delete(
        self,
        id: int,
        force: bool = False,
    ) -> None:
        chat = await self.get(id)
        if chat.type == ChatType.PRIVATE and not force:
            raise InvalidInput("Private chat cannot be deleted")

        stmt = delete(Chat).where(Chat.id == id)

        await self._execute(stmt)

    @staticmethod
    def _apply_filters(
        stmt: Select[tuple[Chat]],
        **filters: Unpack[ChatGetListFilters],
    ) -> Select[tuple[Chat]]:
        if (type := filters.get("type")) is not None:
            stmt = stmt.where(Chat.type == type)

        if (types := filters.get("types")) is not None:
            stmt = stmt.where(Chat.type.in_(types))

        if (ids := filters.get("ids")) is not None:
            stmt = stmt.where(Chat.id.in_(ids))

        if (search_query := filters.get("search_query")) is not None:
            peers = (
                select(ChatParticipant.chat_id)
                .join(User, User.id == ChatParticipant.user_id)
                .where(User.full_name.icontains(search_query))
            )

            if (exclude_user_id := filters.get("search_exclude_user_id")) is not None:
                peers = peers.where(ChatParticipant.user_id != exclude_user_id)

            stmt = stmt.where(
                or_(
                    Chat.title.icontains(search_query),
                    Chat.university_group_name.icontains(search_query),
                    Chat.id.in_(peers),
                )
            )

        return stmt

    async def get_list(
        self,
        pagination: BasePagination | None = None,
        **filters: Unpack[ChatGetListFilters],
    ) -> list[ChatResponse]:
        last_message_at = (
            select(
                Message.chat_id,
                func.max(Message.created_at).label("last_message_at"),
            )
            .group_by(Message.chat_id)
            .subquery()
        )

        stmt = select(Chat).outerjoin(
            last_message_at, last_message_at.c.chat_id == Chat.id
        )

        stmt = self._apply_filters(stmt=stmt, **filters)

        stmt = stmt.order_by(
            func.coalesce(last_message_at.c.last_message_at, Chat.created_at).desc()
        )

        stmt = self._apply_pagination(stmt=stmt, pagination=pagination)

        res = await self._execute(stmt)

        return [
            ChatResponse.model_validate(instance) for instance in res.scalars().all()
        ]

    async def count(
        self,
        **filters: Unpack[ChatGetListFilters],
    ) -> int:
        stmt = select(Chat)

        stmt = self._apply_filters(stmt=stmt, **filters)

        stmt = self._get_count_stmt(stmt)

        res = await self._execute(stmt)

        return res.scalar_one()
