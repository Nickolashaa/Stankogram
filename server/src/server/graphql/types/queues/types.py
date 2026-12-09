from typing import Self

import strawberry

from ....services.queues.schemas import QueueMemberResponse, QueueResponse
from ..auth import IUser
from ..base import IBaseType


@strawberry.type
class QueueMember(IBaseType, IUser):
    position: int

    @classmethod
    def from_schema(cls, instance: QueueMemberResponse) -> Self:
        return cls(
            id=instance.id,
            user_id=instance.user_id,
            position=instance.position,
            created_at=instance.created_at,
            updated_at=instance.updated_at,
        )


@strawberry.type
class Queue(IBaseType):
    university_group_id: int
    title: str
    members: list[QueueMember]

    @classmethod
    def from_schema(cls, instance: QueueResponse) -> Self:
        return cls(
            id=instance.id,
            university_group_id=instance.university_group_id,
            title=instance.title,
            members=[QueueMember.from_schema(member) for member in instance.members],
            created_at=instance.created_at,
            updated_at=instance.updated_at,
        )
