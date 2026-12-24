import strawberry

from .attachments.mutations import AttachmentMutation
from .auth.mutations import AuthMutation
from .auth.queries import AuthQuery
from .chats.mutations import ChatMutation
from .chats.queries import ChatQuery
from .events import EventSubscription
from .messages.mutations import MessageMutation
from .messages.queries import MessageQuery
from .notifications.mutations import NotificationMutation
from .notifications.queries import NotificationQuery
from .queues.mutations import QueueMutation
from .queues.queries import QueueQuery
from .roll_calls.mutations import RollCallMutation
from .schedule import ScheduleMutation, ScheduleQuery
from .stats.queries import StatsQuery
from .universities.mutations import UniversityGroupMutation
from .universities.queries import UniversityGroupQuery


@strawberry.type
class Query(
    AuthQuery,
    ChatQuery,
    MessageQuery,
    NotificationQuery,
    QueueQuery,
    ScheduleQuery,
    StatsQuery,
    UniversityGroupQuery,
):
    @strawberry.field
    async def health() -> int:
        return 200


@strawberry.type
class Mutation(
    AttachmentMutation,
    AuthMutation,
    ChatMutation,
    MessageMutation,
    NotificationMutation,
    QueueMutation,
    RollCallMutation,
    ScheduleMutation,
    UniversityGroupMutation,
):
    pass


@strawberry.type
class Subscription(EventSubscription):
    pass


schema = strawberry.Schema(query=Query, mutation=Mutation, subscription=Subscription)
