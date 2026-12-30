from collections.abc import Sequence

from sqlalchemy import delete, func, insert, select, update
from sqlalchemy.exc import IntegrityError

from ...database.models.auth import Student
from ...database.models.queues import Queue, QueueMember
from ..base import BaseService
from ..exceptions import InvalidInput, ObjectAlreadyExists, ObjectNotFound
from .schemas import QueueMemberResponse, QueueResponse


class QueueService(BaseService):
    async def _get_members(
        self,
        queue_ids: Sequence[int],
    ) -> dict[int, list[QueueMemberResponse]]:
        stmt = (
            select(QueueMember)
            .where(QueueMember.queue_id.in_(queue_ids))
            .order_by(QueueMember.position)
            .execution_options(populate_existing=True)
        )

        res = await self._execute(stmt)

        members: dict[int, list[QueueMemberResponse]] = {}
        for instance in res.scalars().all():
            members.setdefault(instance.queue_id, []).append(
                QueueMemberResponse.model_validate(instance)
            )

        return members

    async def _to_responses(self, instances: Sequence[Queue]) -> list[QueueResponse]:
        members = await self._get_members([instance.id for instance in instances])

        return [
            QueueResponse(
                id=instance.id,
                created_at=instance.created_at,
                updated_at=instance.updated_at,
                university_group_id=instance.university_group_id,
                title=instance.title,
                members=members.get(instance.id, []),
            )
            for instance in instances
        ]

    async def _lock(self, id: int) -> Queue:
        stmt = select(Queue).where(Queue.id == id).with_for_update()

        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            raise ObjectNotFound(f"Queue with id {id} not found")

        return instance

    async def _get_member(self, queue_id: int, user_id: int) -> QueueMember:
        stmt = select(QueueMember).where(
            QueueMember.queue_id == queue_id, QueueMember.user_id == user_id
        )

        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            raise ObjectNotFound(f"User {user_id} is not in queue {queue_id}")

        return instance

    async def _normalize(self, queue_id: int) -> None:
        ranked = (
            select(
                QueueMember.id,
                (
                    func.row_number().over(
                        order_by=(QueueMember.position, QueueMember.id)
                    )
                    - 1
                ).label("rank"),
            )
            .where(QueueMember.queue_id == queue_id)
            .subquery()
        )

        stmt = (
            update(QueueMember)
            .where(QueueMember.id == ranked.c.id)
            .values(position=ranked.c.rank)
            .execution_options(synchronize_session=False)
        )

        await self._execute(stmt)

    async def create(self, university_group_id: int, title: str) -> QueueResponse:
        stmt = (
            insert(Queue)
            .values(university_group_id=university_group_id, title=title)
            .returning(Queue)
        )

        try:
            res = await self._execute(stmt)
        except IntegrityError:
            raise ObjectNotFound(
                f"University group with id {university_group_id} not found"
            )

        return (await self._to_responses([res.scalar_one()]))[0]

    async def get(self, id: int, *, lock: bool = False) -> QueueResponse:
        if lock:
            return (await self._to_responses([await self._lock(id)]))[0]
        stmt = (
            select(Queue)
            .where(Queue.id == id)
            .execution_options(populate_existing=True)
        )

        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            raise ObjectNotFound(f"Queue with id {id} not found")

        return (await self._to_responses([instance]))[0]

    async def get_list(self, university_group_id: int) -> list[QueueResponse]:
        stmt = (
            select(Queue)
            .where(Queue.university_group_id == university_group_id)
            .order_by(Queue.created_at)
        )

        res = await self._execute(stmt)

        return await self._to_responses(res.scalars().all())

    async def update(self, id: int, title: str) -> QueueResponse:
        await self._lock(id)

        stmt = update(Queue).where(Queue.id == id).values(title=title)
        await self._execute(stmt)

        return await self.get(id)

    async def delete(self, id: int) -> QueueResponse:
        await self._lock(id)
        instance = await self.get(id)

        stmt = delete(Queue).where(Queue.id == id)
        await self._execute(stmt)

        return instance

    async def join(self, id: int, user_id: int) -> QueueResponse:
        queue = await self._lock(id)

        res = await self._execute(
            select(Student.university_group_id).where(Student.user_id == user_id)
        )
        if res.scalar_one_or_none() != queue.university_group_id:
            raise InvalidInput("User is not in this university group")

        res = await self._execute(
            select(func.count()).where(QueueMember.queue_id == id)
        )
        position = res.scalar_one()

        stmt = insert(QueueMember).values(
            queue_id=id, user_id=user_id, position=position
        )

        try:
            await self._execute(stmt)
        except IntegrityError:
            raise ObjectAlreadyExists(f"User {user_id} is already in queue {id}")

        return await self.get(id)

    async def leave(self, id: int, user_id: int) -> QueueResponse:
        await self._lock(id)
        member = await self._get_member(id, user_id)

        await self._execute(delete(QueueMember).where(QueueMember.id == member.id))
        await self._normalize(id)

        return await self.get(id)

    async def move(self, id: int, user_id: int, position: int) -> QueueResponse:
        await self._lock(id)
        member = await self._get_member(id, user_id)

        res = await self._execute(
            select(func.count()).where(QueueMember.queue_id == id)
        )
        target = max(0, min(position, res.scalar_one() - 1))
        current = member.position

        if target < current:
            await self._execute(
                update(QueueMember)
                .where(
                    QueueMember.queue_id == id,
                    QueueMember.position >= target,
                    QueueMember.position < current,
                )
                .values(position=QueueMember.position + 1)
                .execution_options(synchronize_session=False)
            )
        elif target > current:
            await self._execute(
                update(QueueMember)
                .where(
                    QueueMember.queue_id == id,
                    QueueMember.position > current,
                    QueueMember.position <= target,
                )
                .values(position=QueueMember.position - 1)
                .execution_options(synchronize_session=False)
            )

        await self._execute(
            update(QueueMember)
            .where(QueueMember.id == member.id)
            .values(position=target)
            .execution_options(synchronize_session=False)
        )

        return await self.get(id)

    async def remove_user(
        self,
        user_id: int,
        university_group_id: int | None = None,
    ) -> list[QueueResponse]:
        stmt = (
            select(QueueMember.queue_id)
            .join(Queue, Queue.id == QueueMember.queue_id)
            .where(QueueMember.user_id == user_id)
            .order_by(QueueMember.queue_id)
        )
        if university_group_id is not None:
            stmt = stmt.where(Queue.university_group_id == university_group_id)

        res = await self._execute(stmt)

        return [await self.leave(queue_id, user_id) for queue_id in res.scalars().all()]
