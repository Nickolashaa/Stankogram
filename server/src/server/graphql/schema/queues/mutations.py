from collections.abc import Awaitable, Callable

import strawberry

from ....enums.events import EventType, ServiceKind
from ....services.events.schemas import QueueEventType
from ....services.exceptions import InvalidInput, ObjectAlreadyExists, ObjectNotFound
from ....services.queues.schemas import QueueResponse
from ...context import AuthorizedAppInfo
from ...permissions.auth import IsAuthenticated
from ...permissions.queues import IsUniversityGroupAdmin
from ...types.errors import (
    InvalidInputError,
    ObjectAlreadyExistsError,
    ObjectNotFoundError,
)
from ...types.queues import Queue
from .events import publish_queue_event

QueueResult = Queue | InvalidInputError | ObjectNotFoundError | ObjectAlreadyExistsError


async def _apply(
    info: AuthorizedAppInfo,
    type: QueueEventType,
    kind: ServiceKind,
    action: Callable[[], Awaitable[QueueResponse]],
    *,
    snapshot_id: int | None = None,
    target_id: int | None = None,
) -> QueueResult:
    try:
        previous = None
        if snapshot_id is not None:
            previous = await info.context.services.queue_service.get(
                snapshot_id, lock=True
            )
        instance = await action()
        history = info.context.history()
        await history.queue(kind, instance, previous=previous, target_id=target_id)
        await history.commit()
    except InvalidInput as e:
        await info.context.session.rollback()
        return InvalidInputError.from_service_exception(e)
    except ObjectNotFound as e:
        await info.context.session.rollback()
        return ObjectNotFoundError.from_service_exception(e)
    except ObjectAlreadyExists as e:
        await info.context.session.rollback()
        return ObjectAlreadyExistsError.from_service_exception(e)

    await publish_queue_event(info, type, instance)

    return Queue.from_schema(instance)


@strawberry.type
class QueueMutation:
    @strawberry.mutation(permission_classes=[IsAuthenticated, IsUniversityGroupAdmin])
    async def create_queue(
        self,
        info: AuthorizedAppInfo,
        university_group_id: int,
        title: str,
    ) -> QueueResult:
        return await _apply(
            info,
            EventType.CREATE_QUEUE,
            ServiceKind.QUEUE_CREATED,
            lambda: info.context.services.queue_service.create(
                university_group_id=university_group_id, title=title
            ),
        )

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsUniversityGroupAdmin])
    async def update_queue(
        self,
        info: AuthorizedAppInfo,
        queue_id: int,
        title: str,
    ) -> QueueResult:
        return await _apply(
            info,
            EventType.UPDATE_QUEUE,
            ServiceKind.QUEUE_RENAMED,
            lambda: info.context.services.queue_service.update(
                id=queue_id, title=title
            ),
            snapshot_id=queue_id,
        )

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsUniversityGroupAdmin])
    async def delete_queue(
        self,
        info: AuthorizedAppInfo,
        queue_id: int,
    ) -> QueueResult:
        return await _apply(
            info,
            EventType.DELETE_QUEUE,
            ServiceKind.QUEUE_DELETED,
            lambda: info.context.services.queue_service.delete(id=queue_id),
        )

    @strawberry.mutation(permission_classes=[IsAuthenticated, IsUniversityGroupAdmin])
    async def move_queue_member(
        self,
        info: AuthorizedAppInfo,
        queue_id: int,
        user_id: int,
        position: int,
    ) -> QueueResult:
        return await _apply(
            info,
            EventType.UPDATE_QUEUE,
            ServiceKind.QUEUE_MOVED,
            lambda: info.context.services.queue_service.move(
                id=queue_id, user_id=user_id, position=position
            ),
            snapshot_id=queue_id,
            target_id=user_id,
        )

    @strawberry.mutation(permission_classes=[IsAuthenticated])
    async def join_queue(
        self,
        info: AuthorizedAppInfo,
        queue_id: int,
    ) -> QueueResult:
        return await _apply(
            info,
            EventType.UPDATE_QUEUE,
            ServiceKind.QUEUE_JOINED,
            lambda: info.context.services.queue_service.join(
                id=queue_id, user_id=info.context.current_user.id
            ),
        )

    @strawberry.mutation(permission_classes=[IsAuthenticated])
    async def leave_queue(
        self,
        info: AuthorizedAppInfo,
        queue_id: int,
    ) -> QueueResult:
        return await _apply(
            info,
            EventType.UPDATE_QUEUE,
            ServiceKind.QUEUE_LEFT,
            lambda: info.context.services.queue_service.leave(
                id=queue_id, user_id=info.context.current_user.id
            ),
        )
