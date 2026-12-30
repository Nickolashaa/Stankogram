from typing import Unpack

from sqlalchemy import Select, delete, insert, select, update
from sqlalchemy.exc import IntegrityError

from ...database.models.schedule import Lesson, LessonGroup
from ...database.models.universities import UniversityGroup
from ..base import BasePagination, BaseService
from ..exceptions import ObjectAlreadyExists, ObjectNotFound
from .schemas import UniversityGroupResponse
from .types import UniversityGroupGetListFilters


class UniversityGroupService(BaseService):
    async def create(self, title: str) -> UniversityGroupResponse:
        stmt = insert(UniversityGroup).values(title=title).returning(UniversityGroup)

        try:
            res = await self._execute(stmt)
        except IntegrityError:
            raise ObjectAlreadyExists(f"University group {title} already exists")

        return UniversityGroupResponse.model_validate(res.scalar_one())

    async def get(self, id: int, *, lock: bool = False) -> UniversityGroupResponse:
        stmt = select(UniversityGroup).where(UniversityGroup.id == id)
        if lock:
            stmt = stmt.with_for_update()

        res = await self._execute(stmt)
        instance = res.scalar_one_or_none()
        if instance is None:
            raise ObjectNotFound(f"University group with id {id} not found")

        return UniversityGroupResponse.model_validate(instance)

    async def update(self, id: int, title: str) -> UniversityGroupResponse:
        await self.get(id)

        stmt = (
            update(UniversityGroup)
            .where(UniversityGroup.id == id)
            .values(title=title)
            .returning(UniversityGroup)
        )

        try:
            res = await self._execute(stmt)
        except IntegrityError:
            raise ObjectAlreadyExists(f"University group {title} already exists")

        return UniversityGroupResponse.model_validate(res.scalar_one())

    async def delete(self, id: int) -> None:
        await self.get(id)

        affected = await self._execute(
            delete(LessonGroup)
            .where(LessonGroup.group_id == id)
            .returning(LessonGroup.lesson_id)
        )
        if lesson_ids := affected.scalars().all():
            await self._execute(
                delete(Lesson).where(
                    Lesson.id.in_(lesson_ids),
                    ~select(LessonGroup.id)
                    .where(LessonGroup.lesson_id == Lesson.id)
                    .exists(),
                )
            )
        await self._execute(delete(UniversityGroup).where(UniversityGroup.id == id))

    @staticmethod
    def _apply_filters(
        stmt: Select[tuple[UniversityGroup]],
        **filters: Unpack[UniversityGroupGetListFilters],
    ) -> Select[tuple[UniversityGroup]]:
        if (ids := filters.get("ids")) is not None:
            stmt = stmt.where(UniversityGroup.id.in_(ids))

        if (search_query := filters.get("search_query")) is not None:
            stmt = stmt.where(UniversityGroup.title.icontains(search_query))

        return stmt

    async def get_list(
        self,
        pagination: BasePagination | None = None,
        **filters: Unpack[UniversityGroupGetListFilters],
    ) -> list[UniversityGroupResponse]:
        stmt = select(UniversityGroup).order_by(UniversityGroup.title)

        stmt = self._apply_filters(stmt, **filters)

        stmt = self._apply_pagination(stmt=stmt, pagination=pagination)

        res = await self._execute(stmt)

        return [
            UniversityGroupResponse.model_validate(instance)
            for instance in res.scalars().all()
        ]
