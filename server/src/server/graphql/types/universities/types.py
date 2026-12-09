from typing import Self

import strawberry

from ....services.universities.schemas import UniversityGroupResponse
from ..base import IBaseType


@strawberry.type
class UniversityGroup(IBaseType):
    title: str

    @classmethod
    def from_schema(cls, instance: UniversityGroupResponse) -> Self:
        return cls(
            id=instance.id,
            title=instance.title,
            created_at=instance.created_at,
            updated_at=instance.updated_at,
        )
