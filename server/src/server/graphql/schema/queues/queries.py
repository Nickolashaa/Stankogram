import strawberry

from ...context import AuthorizedAppInfo
from ...permissions.auth import IsAuthenticated
from ...permissions.queues import IsUniversityGroupMember
from ...types.queues import Queue


@strawberry.type
class QueueQuery:
    @strawberry.field(permission_classes=[IsAuthenticated, IsUniversityGroupMember])
    async def queues(
        self,
        info: AuthorizedAppInfo,
        university_group_id: int,
    ) -> list[Queue]:
        return [
            Queue.from_schema(instance)
            for instance in await info.context.services.queue_service.get_list(
                university_group_id
            )
        ]
