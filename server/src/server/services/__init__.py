from .attachments import AttachmentService
from .auth import AuthService
from .base import Schema
from .chats import ChatService
from .chats.participants import ChatParticipantService
from .events import EventService
from .messages import MessageService
from .notifications import NotificationService
from .password_reset import PasswordResetService
from .presence import PresenceService
from .queues import QueueService
from .rate_limit import RateLimitService
from .roll_calls import RollCallService
from .schedule.service import ScheduleService
from .stats import StatsService
from .storage import StorageService
from .universities import UniversityGroupService


class Services(Schema):
    attachment_service: AttachmentService
    auth_service: AuthService
    chat_service: ChatService
    chat_participant_service: ChatParticipantService
    message_service: MessageService
    notification_service: NotificationService
    event_service: EventService
    password_reset_service: PasswordResetService
    presence_service: PresenceService
    queue_service: QueueService
    rate_limit_service: RateLimitService
    roll_call_service: RollCallService
    schedule_service: ScheduleService
    stats_service: StatsService
    storage_service: StorageService
    university_group_service: UniversityGroupService
