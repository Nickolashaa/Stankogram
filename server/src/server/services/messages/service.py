from typing import Unpack

from cryptography.fernet import Fernet
from sqlalchemy import Select, and_, delete, func, insert, literal, or_, select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ...database.models.chats import Chat, ChatParticipant
from ...database.models.messages import ChatServiceMessage, Message
from ...enums.chats import ChatType
from ..base import BasePagination, BaseService
from ..exceptions import ObjectNotFound
from .schemas import MessageResponse, ServiceMessageResponse
from .types import MessageCreateParams, MessageGetListFilters, MessageUpdateParams


class MessageService(BaseService):
    def __init__(
        self,
        session: AsyncSession,
        fernet: Fernet,
    ):
        super().__init__(session)
        self._fernet = fernet

    async def create(
        self,
        **values: Unpack[MessageCreateParams],
    ) -> MessageResponse:
        stmt = (
            insert(Message)
            .values(
                chat_id=values.get("chat_id"),
                user_id=values.get("user_id"),
                encrypted_text=self._fernet.encrypt(
                    values.get("text").encode()
                ).decode(),
                reply_to_message_id=values.get("reply_to_message_id"),
            )
            .returning(Message)
        )
        try:
            res = await self._execute(stmt)
        except IntegrityError as e:
            if "fk_messages_chat_id" in str(e.orig):
                raise ObjectNotFound(f"Chat with id {values.get('chat_id')} not found")
            if "fk_messages_user_id" in str(e.orig):
                raise ObjectNotFound(f"User with id {values.get('user_id')} not found")
            if "fk_messages_reply_to_message_id" in str(e.orig):
                raise ObjectNotFound(
                    f"Message with id {values.get('reply_to_message_id')} not found"
                )
            raise

        instance = res.scalar_one()

        return MessageResponse.from_ORM(fernet=self._fernet, instance=instance)

    async def get(self, id: int) -> MessageResponse:
        stmt = select(Message).where(Message.id == id)

        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            raise ObjectNotFound(f"Message with id {id} not found")

        return MessageResponse.from_ORM(fernet=self._fernet, instance=instance)

    async def get_or_none(self, id: int) -> MessageResponse | None:
        stmt = select(Message).where(Message.id == id)

        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            return None

        return MessageResponse.from_ORM(fernet=self._fernet, instance=instance)

    async def update(
        self,
        id: int,
        **values: Unpack[MessageUpdateParams],
    ) -> MessageResponse:
        stmt = (
            update(Message)
            .where(Message.id == id)
            .values(
                encrypted_text=self._fernet.encrypt(
                    values.get("text").encode()
                ).decode(),
            )
            .returning(Message)
        )
        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            raise ObjectNotFound(f"Message with id {id} not found")

        return MessageResponse.from_ORM(fernet=self._fernet, instance=instance)

    async def can_pin(self, message_id: int, user_id: int) -> bool:
        stmt = (
            select(ChatParticipant.id)
            .join(Chat, Chat.id == ChatParticipant.chat_id)
            .join(Message, Message.chat_id == Chat.id)
            .where(
                Message.id == message_id,
                ChatParticipant.user_id == user_id,
                ChatParticipant.is_muted.is_(False),
                or_(Chat.type == ChatType.PRIVATE, ChatParticipant.is_admin),
            )
            .with_for_update(of=ChatParticipant, read=True)
        )
        return (await self._execute(stmt)).scalar_one_or_none() is not None

    async def set_pinned(self, id: int, pinned: bool) -> tuple[MessageResponse, bool]:
        stmt = (
            update(Message)
            .where(
                Message.id == id,
                Message.pinned_at.is_(None)
                if pinned
                else Message.pinned_at.is_not(None),
            )
            .values(
                pinned_at=func.clock_timestamp() if pinned else None,
                updated_at=Message.updated_at,
            )
            .returning(Message)
        )
        row = (await self._execute(stmt)).scalar_one_or_none()
        if row is None:
            return await self.get(id), False
        return MessageResponse.from_ORM(row, self._fernet), True

    async def history(
        self, chat_id: int, pagination: BasePagination
    ) -> tuple[list[MessageResponse | ServiceMessageResponse], int]:
        # Page the small index keys first, then load only the selected payloads.
        keys = (
            select(Message.id, Message.created_at, literal(False).label("service"))
            .where(Message.chat_id == chat_id)
            .union_all(
                select(
                    ChatServiceMessage.id, ChatServiceMessage.created_at, literal(True)
                ).where(ChatServiceMessage.chat_id == chat_id)
            )
            .subquery()
        )
        total = (
            await self._execute(select(func.count()).select_from(keys))
        ).scalar_one()
        page = (
            select(keys)
            .order_by(keys.c.created_at.desc(), keys.c.service.desc(), keys.c.id.desc())
            .limit(pagination.limit)
            .offset(pagination.offset)
            .subquery()
        )
        stmt = (
            select(Message, ChatServiceMessage)
            .select_from(page)
            .outerjoin(Message, and_(~page.c.service, Message.id == page.c.id))
            .outerjoin(
                ChatServiceMessage,
                and_(page.c.service, ChatServiceMessage.id == page.c.id),
            )
            .order_by(page.c.created_at.desc(), page.c.service.desc(), page.c.id.desc())
        )
        rows = await self._execute(stmt)
        return [
            MessageResponse.from_ORM(message, self._fernet)
            if message is not None
            else ServiceMessageResponse.from_ORM(service, self._fernet)
            for message, service in rows
        ], total

    async def get_position(
        self, id: int, include_service_messages: bool = False
    ) -> int:
        message = await self.get(id)

        stmt = (
            select(func.count())
            .select_from(Message)
            .where(
                Message.chat_id == message.chat_id,
                or_(
                    Message.created_at > message.created_at,
                    and_(
                        Message.created_at == message.created_at,
                        Message.id > message.id,
                    ),
                ),
            )
        )

        position = (await self._execute(stmt)).scalar_one()
        if include_service_messages:
            newer = select(func.count()).where(
                ChatServiceMessage.chat_id == message.chat_id,
                ChatServiceMessage.created_at >= message.created_at,
            )
            position += (await self._execute(newer)).scalar_one()
        return position

    async def delete(self, id: int) -> None:
        stmt = delete(Message).where(Message.id == id)
        await self._execute(stmt)

    @staticmethod
    def _apply_filters(
        stmt: Select[tuple[Message]],
        **filters: Unpack[MessageGetListFilters],
    ) -> Select[tuple[Message]]:
        if filters.get("pinned_only"):
            stmt = stmt.where(Message.pinned_at.is_not(None))

        if (chat_id := filters.get("chat_id")) is not None:
            stmt = stmt.where(Message.chat_id == chat_id)

        if (chat_ids := filters.get("chat_ids")) is not None:
            stmt = stmt.where(Message.chat_id.in_(chat_ids))

        if (ids := filters.get("ids")) is not None:
            stmt = stmt.where(Message.id.in_(ids))

        return stmt

    async def get_list(
        self,
        pagination: BasePagination | None = None,
        **filters: Unpack[MessageGetListFilters],
    ) -> list[MessageResponse]:
        order = Message.pinned_at if filters.get("pinned_only") else Message.created_at
        stmt = select(Message).order_by(order.desc(), Message.id.desc())

        stmt = self._apply_filters(stmt=stmt, **filters)

        stmt = self._apply_pagination(stmt=stmt, pagination=pagination)

        res = await self._execute(stmt)

        return [
            MessageResponse.from_ORM(fernet=self._fernet, instance=instance)
            for instance in res.scalars().all()
        ]

    async def count(
        self,
        **filters: Unpack[MessageGetListFilters],
    ) -> int:
        stmt = select(Message)

        stmt = self._apply_filters(stmt=stmt, **filters)

        stmt = self._get_count_stmt(stmt)

        res = await self._execute(stmt)

        return res.scalar_one()
