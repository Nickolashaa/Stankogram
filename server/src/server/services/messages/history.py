from cryptography.fernet import Fernet
from sqlalchemy import insert, select
from sqlalchemy.ext.asyncio import AsyncSession

from ...database.models.auth import User
from ...database.models.chats import Chat, ChatParticipant
from ...database.models.messages import ChatServiceMessage
from ...enums.chats import ChatType
from ...enums.events import ServiceKind
from ..auth.schemas import UserResponse
from ..base import BaseService
from ..chats.participants.schemas import ChatParticipantResponse
from ..events import EventService
from ..events.schemas import ServiceMessageEventSchema
from ..queues.schemas import QueueResponse
from .schemas import ServiceData, ServiceMessageResponse


class HistoryRecorder(BaseService):
    """One mutation's encrypted snapshots and their post-commit deliveries."""

    def __init__(
        self,
        session: AsyncSession,
        fernet: Fernet,
        events: EventService,
        actor: UserResponse,
    ):
        super().__init__(session)
        self._fernet = fernet
        self._events = events
        self._actor = actor
        self._pending: list[ServiceMessageResponse] = []

    async def record(
        self,
        chat_id: int,
        kind: ServiceKind,
        *,
        target_id: int | None = None,
        title: str | None = None,
        previous_title: str | None = None,
        amount: int | None = None,
        from_position: int | None = None,
        to_position: int | None = None,
        message_id: int | None = None,
        queue_id: int | None = None,
        roll_call_id: int | None = None,
    ) -> None:
        chat_type = (
            await self._execute(select(Chat.type).where(Chat.id == chat_id))
        ).scalar_one()
        if chat_type == ChatType.PRIVATE and kind not in (
            ServiceKind.PIN,
            ServiceKind.UNPIN,
        ):
            return
        actor = f"{self._actor.name} {self._actor.surname}"
        if self._actor.is_admin and kind != ServiceKind.MEMBER_LEFT:
            membership = select(ChatParticipant.id).where(
                ChatParticipant.chat_id == chat_id,
                ChatParticipant.user_id == self._actor.id,
            )
            if (await self._execute(membership)).scalar_one_or_none() is None:
                actor = "Администратор"
        target = None
        if target_id is not None:
            name, surname = (
                await self._execute(
                    select(User.name, User.surname).where(User.id == target_id)
                )
            ).one()
            target = f"{name} {surname}"
        data = ServiceData(
            actor=actor,
            target=target,
            target_id=target_id,
            title=title,
            previous_title=previous_title,
            amount=amount,
            from_position=from_position,
            to_position=to_position,
        )
        stmt = (
            insert(ChatServiceMessage)
            .values(
                chat_id=chat_id,
                kind=kind.value,
                message_id=message_id,
                queue_id=queue_id,
                roll_call_id=roll_call_id,
                encrypted_data=self._fernet.encrypt(
                    data.model_dump_json(exclude_none=True).encode()
                ).decode(),
            )
            .returning(ChatServiceMessage)
        )
        row = (await self._execute(stmt)).scalar_one()
        self._pending.append(ServiceMessageResponse.from_ORM(row, self._fernet))

    async def queue(
        self,
        kind: ServiceKind,
        current: QueueResponse,
        *,
        previous: QueueResponse | None = None,
        target_id: int | None = None,
    ) -> None:
        stmt = select(Chat.id).where(
            Chat.university_group_id == current.university_group_id
        )
        chat_id = (await self._execute(stmt)).scalar_one_or_none()
        if chat_id is None:
            return

        old = new = None
        previous_title = None
        if kind == ServiceKind.QUEUE_RENAMED and previous:
            previous_title = previous.title
            if previous_title == current.title:
                return
        if kind == ServiceKind.QUEUE_MOVED and previous:
            old, new = (
                next(
                    member.position + 1
                    for member in queue.members
                    if member.user_id == target_id
                )
                for queue in (previous, current)
            )
            if old == new:
                return
        await self.record(
            chat_id,
            kind,
            queue_id=current.id,
            title=current.title,
            previous_title=previous_title,
            target_id=target_id,
            from_position=old,
            to_position=new,
        )

    async def permissions(
        self,
        current: ChatParticipantResponse,
        previous: ChatParticipantResponse | None = None,
    ) -> None:
        chat_id = current.chat_id
        if current.is_admin != bool(previous and previous.is_admin):
            chat_type = (
                await self._execute(select(Chat.type).where(Chat.id == chat_id))
            ).scalar_one()
            if chat_type == ChatType.UNIVERSITY:
                kind = (
                    ServiceKind.HEAD_GRANTED
                    if current.is_admin
                    else ServiceKind.HEAD_REVOKED
                )
            else:
                kind = (
                    ServiceKind.ADMIN_GRANTED
                    if current.is_admin
                    else ServiceKind.ADMIN_REVOKED
                )
            await self.record(chat_id, kind, target_id=current.user_id)
        if current.is_muted != bool(previous and previous.is_muted):
            kind = ServiceKind.MUTED if current.is_muted else ServiceKind.UNMUTED
            await self.record(chat_id, kind, target_id=current.user_id)

    async def commit(self) -> None:
        recipients: dict[int, list[int]] = {}
        if self._pending:
            stmt = select(ChatParticipant.chat_id, ChatParticipant.user_id).where(
                ChatParticipant.chat_id.in_({item.chat_id for item in self._pending})
            )
            for chat_id, user_id in await self._execute(stmt):
                recipients.setdefault(chat_id, []).append(user_id)
        await self._session.commit()
        for item in self._pending:
            if users := recipients.get(item.chat_id):
                await self._events.publish(
                    users, ServiceMessageEventSchema(message=item)
                )
        self._pending.clear()
