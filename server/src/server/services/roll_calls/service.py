from collections.abc import Sequence
from datetime import UTC, datetime

from sqlalchemy import Select, delete, insert, select
from sqlalchemy.exc import IntegrityError

from ...database.models.messages import Message
from ...database.models.roll_calls import RollCall, RollCallMark
from ..base import BaseService
from ..exceptions import InvalidInput, ObjectAlreadyExists, ObjectNotFound
from .schemas import RollCallMarkResponse, RollCallResponse


class RollCallService(BaseService):
    @staticmethod
    def _select() -> Select[tuple[RollCall, int]]:
        return (
            select(RollCall, Message.chat_id)
            .join(Message, Message.id == RollCall.message_id)
            .execution_options(populate_existing=True)
        )

    async def _to_responses(
        self,
        rows: Sequence[tuple[RollCall, int]],
    ) -> list[RollCallResponse]:
        stmt = (
            select(RollCallMark)
            .where(RollCallMark.roll_call_id.in_([row[0].id for row in rows]))
            .order_by(RollCallMark.created_at, RollCallMark.id)
        )
        res = await self._execute(stmt)

        marks: dict[int, list[RollCallMarkResponse]] = {}
        for mark in res.scalars().all():
            marks.setdefault(mark.roll_call_id, []).append(
                RollCallMarkResponse.model_validate(mark)
            )

        return [
            RollCallResponse(
                id=instance.id,
                created_at=instance.created_at,
                updated_at=instance.updated_at,
                message_id=instance.message_id,
                chat_id=chat_id,
                deadline=instance.deadline,
                marks=marks.get(instance.id, []),
            )
            for instance, chat_id in rows
        ]

    async def create(self, message_id: int, deadline: datetime) -> RollCallResponse:
        if deadline.tzinfo is None:
            raise InvalidInput("Roll call deadline must include timezone")

        if deadline <= datetime.now(UTC):
            raise InvalidInput("Roll call deadline must be in the future")

        stmt = (
            insert(RollCall)
            .values(message_id=message_id, deadline=deadline)
            .returning(RollCall.id)
        )
        res = await self._execute(stmt)

        return await self.get(res.scalar_one())

    async def get(self, id: int) -> RollCallResponse:
        res = await self._execute(self._select().where(RollCall.id == id))
        row = res.one_or_none()
        if row is None:
            raise ObjectNotFound(f"Roll call with id {id} not found")

        return (await self._to_responses([row.tuple()]))[0]

    async def get_list(self, message_ids: Sequence[int]) -> list[RollCallResponse]:
        res = await self._execute(
            self._select().where(RollCall.message_id.in_(message_ids))
        )

        return await self._to_responses([row.tuple() for row in res.all()])

    async def _ensure_open(self, id: int) -> None:
        roll_call = await self.get(id)
        if roll_call.deadline <= datetime.now(UTC):
            raise InvalidInput("Roll call is closed")

    async def mark(self, id: int, user_id: int) -> RollCallResponse:
        await self._ensure_open(id)

        stmt = insert(RollCallMark).values(roll_call_id=id, user_id=user_id)
        try:
            await self._execute(stmt)
        except IntegrityError:
            raise ObjectAlreadyExists(f"User {user_id} already marked roll call {id}")

        return await self.get(id)

    async def unmark(self, id: int, user_id: int) -> RollCallResponse:
        await self._ensure_open(id)

        stmt = (
            delete(RollCallMark)
            .where(RollCallMark.roll_call_id == id, RollCallMark.user_id == user_id)
            .returning(RollCallMark.id)
        )
        res = await self._execute(stmt)
        if res.scalar_one_or_none() is None:
            raise ObjectNotFound(f"User {user_id} has not marked roll call {id}")

        return await self.get(id)
