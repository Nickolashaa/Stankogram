from datetime import datetime
from typing import Self

import strawberry

from ....services.roll_calls.schemas import RollCallMarkResponse, RollCallResponse
from ..auth import IUser
from ..base import IBaseType


@strawberry.type
class RollCallMark(IBaseType, IUser):
    @classmethod
    def from_schema(cls, instance: RollCallMarkResponse) -> Self:
        return cls(
            id=instance.id,
            user_id=instance.user_id,
            created_at=instance.created_at,
            updated_at=instance.updated_at,
        )


@strawberry.type
class RollCall(IBaseType):
    message_id: int
    chat_id: int
    deadline: datetime
    marks: list[RollCallMark]

    @classmethod
    def from_schema(cls, instance: RollCallResponse) -> Self:
        return cls(
            id=instance.id,
            message_id=instance.message_id,
            chat_id=instance.chat_id,
            deadline=instance.deadline,
            marks=[RollCallMark.from_schema(mark) for mark in instance.marks],
            created_at=instance.created_at,
            updated_at=instance.updated_at,
        )
