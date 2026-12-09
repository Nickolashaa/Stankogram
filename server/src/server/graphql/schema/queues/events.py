from ....services.events.schemas import QueueEventSchema, QueueEventType
from ....services.queues.schemas import QueueResponse
from ...context import AuthorizedAppInfo


async def publish_queue_event(
    info: AuthorizedAppInfo,
    type: QueueEventType,
    queue: QueueResponse,
) -> None:
    users = await info.context.services.auth_service.get_list(
        university_group_id=queue.university_group_id
    )

    await info.context.services.event_service.publish(
        [user.id for user in users],
        QueueEventSchema(type=type, queue=queue),
    )
