from typing import Unpack

from sqlalchemy import Select, delete, insert, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ....database.models.chats import ChatParticipant
from ....enums.chats import ChatType
from ...base import BasePagination, BaseService
from ...exceptions import InvalidInput, ObjectAlreadyExists, ObjectNotFound
from ..service import ChatService
from .schemas import ChatParticipantResponse
from .types import (
    ChatParticipantCreateParams,
    ChatParticipantGetListFilters,
)


class ChatParticipantService(BaseService):
    def __init__(
        self,
        session: AsyncSession,
        chat_service: ChatService,
    ) -> None:
        super().__init__(session)
        self._chat_service = chat_service

    async def create(
        self,
        **values: Unpack[ChatParticipantCreateParams],
    ) -> ChatParticipantResponse:
        chat = await self._chat_service.get(values.get("chat_id"))
        if chat.type == ChatType.PRIVATE:
            participants_count = await self.count(chat_id=chat.id)
            if participants_count >= 2:
                raise InvalidInput(
                    "You cannot change the participants of a private chat"
                )

        stmt = insert(ChatParticipant).values(**values).returning(ChatParticipant)

        try:
            res = await self._execute(stmt)
        except IntegrityError as e:
            if "uq_user_chat" in str(e.orig):
                raise ObjectAlreadyExists("User already exists in this chat")
            if "fk_chat_participants_user_id" in str(e.orig):
                raise ObjectNotFound(f"User with id {values.get('user_id')} not found")
            raise

        instance = res.scalar_one()

        return ChatParticipantResponse.model_validate(instance)

    async def delete(
        self,
        chat_id: int,
        user_id: int,
    ) -> None:
        chat = await self._chat_service.get(chat_id)
        if chat.type == ChatType.PRIVATE:
            raise InvalidInput("You cannot change the participants of a private chat")

        stmt = delete(ChatParticipant).where(
            ChatParticipant.chat_id == chat_id, ChatParticipant.user_id == user_id
        )
        await self._execute(stmt)

    async def leave(
        self,
        chat_id: int,
        user_id: int,
    ) -> ChatParticipantResponse | None:
        chat = await self._chat_service.get(chat_id, lock=True)
        if chat.type == ChatType.PRIVATE:
            raise InvalidInput("You cannot leave a private chat")

        if chat.type == ChatType.UNIVERSITY:
            raise InvalidInput("You cannot leave a university chat")

        link = await self.get_or_none(chat_id=chat_id, user_id=user_id)
        if link is None:
            raise ObjectNotFound(
                f"User with id {user_id} not in chat with id {chat_id}"
            )

        await self.delete(chat_id=chat_id, user_id=user_id)

        remaining = await self.get_list(chat_id=chat_id)
        if not remaining:
            return

        if not link.is_admin:
            return

        admins_count = await self.count(chat_id=chat_id, is_admin=True)
        if admins_count > 0:
            return

        return await self.update(
            chat_id=chat_id,
            user_id=min(remaining, key=lambda item: item.id).user_id,
            is_admin=True,
        )

    async def purge_user(
        self,
        user_id: int,
    ) -> list[ChatParticipantResponse]:
        transfers: list[ChatParticipantResponse] = []
        links = await self.get_list(user_id=user_id)

        for link in links:
            chat = await self._chat_service.get(link.chat_id)

            if chat.type == ChatType.PRIVATE:
                await self._chat_service.delete(link.chat_id, force=True)
                continue

            if chat.type == ChatType.UNIVERSITY:
                await self.delete(chat_id=link.chat_id, user_id=user_id)
                continue

            transfer = await self.leave(chat_id=link.chat_id, user_id=user_id)
            if transfer:
                transfers.append(transfer)
            if await self.count(chat_id=link.chat_id) == 0:
                await self._chat_service.delete(link.chat_id)

        return transfers

    @staticmethod
    def _apply_filters(
        stmt: Select[tuple[ChatParticipant]],
        **filters: Unpack[ChatParticipantGetListFilters],
    ) -> Select[tuple[ChatParticipant]]:
        if (chat_id := filters.get("chat_id")) is not None:
            stmt = stmt.where(ChatParticipant.chat_id == chat_id)

        if (chat_ids := filters.get("chat_ids")) is not None:
            stmt = stmt.where(ChatParticipant.chat_id.in_(chat_ids))

        if (user_id := filters.get("user_id")) is not None:
            stmt = stmt.where(ChatParticipant.user_id == user_id)

        if (exclude_user_ids := filters.get("exclude_user_ids")) is not None:
            stmt = stmt.where(ChatParticipant.user_id.not_in(exclude_user_ids))

        if (user_ids := filters.get("user_ids")) is not None:
            stmt = stmt.where(ChatParticipant.user_id.in_(user_ids))

        if (is_admin := filters.get("is_admin")) is not None:
            stmt = stmt.where(ChatParticipant.is_admin == is_admin)

        if (is_muted := filters.get("is_muted")) is not None:
            stmt = stmt.where(ChatParticipant.is_muted == is_muted)

        return stmt

    async def get_list(
        self,
        pagination: BasePagination | None = None,
        **filters: Unpack[ChatParticipantGetListFilters],
    ) -> list[ChatParticipantResponse]:
        stmt = select(ChatParticipant)

        stmt = self._apply_filters(stmt, **filters)

        stmt = self._apply_pagination(stmt=stmt, pagination=pagination)

        res = await self._execute(stmt)

        return [
            ChatParticipantResponse.model_validate(instance)
            for instance in res.scalars().all()
        ]

    async def count(
        self,
        **filters: Unpack[ChatParticipantGetListFilters],
    ) -> int:
        stmt = select(ChatParticipant)

        stmt = self._apply_filters(stmt, **filters)

        stmt = self._get_count_stmt(stmt)

        res = await self._execute(stmt)

        return res.scalar_one()

    async def update(
        self,
        **values: Unpack[ChatParticipantCreateParams],
    ) -> ChatParticipantResponse:
        stmt = select(ChatParticipant).where(
            ChatParticipant.user_id == values.get("user_id"),
            ChatParticipant.chat_id == values.get("chat_id"),
        )
        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            raise ObjectNotFound(
                f"User {values.get('user_id')} not recipient chat "
                f"{values.get('chat_id')}"
            )

        stmt = (
            update(ChatParticipant)
            .where(ChatParticipant.id == instance.id)
            .values(**values)
            .returning(ChatParticipant)
        )
        res = await self._execute(stmt)
        instance = res.scalar_one()

        return ChatParticipantResponse.model_validate(instance)

    async def get_or_none(
        self,
        chat_id: int,
        user_id: int,
        *,
        lock: bool = False,
    ) -> ChatParticipantResponse | None:
        stmt = select(ChatParticipant).where(
            ChatParticipant.chat_id == chat_id, ChatParticipant.user_id == user_id
        )
        if lock:
            stmt = stmt.with_for_update()
        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            return None
        return ChatParticipantResponse.model_validate(instance)

    async def move_to_university_group(
        self,
        user_id: int,
        old_university_group_id: int | None,
        new_university_group_id: int | None,
    ) -> tuple[ChatParticipantResponse | None, ChatParticipantResponse | None]:
        if old_university_group_id == new_university_group_id:
            return None, None

        removed: ChatParticipantResponse | None = None
        if old_university_group_id is not None:
            old_chat = await self._chat_service.get_by_university_group_or_none(
                old_university_group_id
            )
            if old_chat is not None:
                removed = await self.get_or_none(chat_id=old_chat.id, user_id=user_id)
                if removed is not None:
                    await self.delete(chat_id=old_chat.id, user_id=user_id)

        added: ChatParticipantResponse | None = None
        if new_university_group_id is not None:
            new_chat = await self._chat_service.get_by_university_group_or_none(
                new_university_group_id
            )
            if new_chat is not None:
                added = await self.create(chat_id=new_chat.id, user_id=user_id)

        return removed, added

    async def is_private_chat_exists(
        self,
        first_user_id: int,
        second_user_id: int,
    ) -> bool:
        links = await self.get_list(user_ids=[first_user_id, second_user_id])

        chat_ids_by_user: dict[int, set[int]] = {}
        for link in links:
            chat_ids_by_user.setdefault(link.user_id, set()).add(link.chat_id)

        shared_chat_ids = chat_ids_by_user.get(
            first_user_id, set()
        ) & chat_ids_by_user.get(second_user_id, set())
        if not shared_chat_ids:
            return False

        chats = await self._chat_service.get_list(ids=list(shared_chat_ids))

        return any(chat.type == ChatType.PRIVATE for chat in chats)
