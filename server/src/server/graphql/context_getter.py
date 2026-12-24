from typing import Annotated

from fastapi import Cookie, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.requests import HTTPConnection

from ..dependencies.attachments import get_attachment_service
from ..dependencies.auth import get_auth_service, get_current_user
from ..dependencies.chats import get_chat_participant_service, get_chat_service
from ..dependencies.events import get_event_service
from ..dependencies.messages import get_message_service
from ..dependencies.notifications import get_notification_service
from ..dependencies.password_reset import get_password_reset_service
from ..dependencies.presence import get_presence_service
from ..dependencies.queues import get_queue_service
from ..dependencies.rate_limit import get_rate_limit_service
from ..dependencies.roll_calls import get_roll_call_service
from ..dependencies.session import get_session
from ..dependencies.stats import get_stats_service
from ..dependencies.storage import get_storage_service
from ..dependencies.universities import get_university_group_service
from ..services import Services
from ..services.attachments import AttachmentService
from ..services.auth import AuthService
from ..services.auth.schemas import UserResponse
from ..services.chats import ChatService
from ..services.chats.participants import ChatParticipantService
from ..services.events import EventService
from ..services.messages import MessageService
from ..services.notifications import NotificationService
from ..services.password_reset import PasswordResetService
from ..services.presence import PresenceService
from ..services.queues import QueueService
from ..services.rate_limit import RateLimitService
from ..services.roll_calls import RollCallService
from ..services.schedule.service import ScheduleService
from ..services.stats import StatsService
from ..services.storage import StorageService
from ..services.universities import UniversityGroupService
from .context import AuthorizedContext, Context
from .data_loaders import DataLoaders
from .data_loaders.attachments import build_attachments_by_message_id_loader
from .data_loaders.auth import build_users_loader
from .data_loaders.chats import (
    build_chat_participants_by_chat_id_loader,
    build_chats_loader,
)
from .data_loaders.messages import (
    build_last_message_by_chat_id_loader,
    build_messages_loader,
)
from .data_loaders.presence import build_presence_loader
from .data_loaders.roll_calls import build_roll_call_by_message_id_loader
from .data_loaders.universities import build_university_groups_loader


def _get_client_ip(connection: HTTPConnection) -> str:
    forwarded_for = connection.headers.get("x-forwarded-for")
    if forwarded_for:
        return forwarded_for.rsplit(",", 1)[-1].strip()

    return connection.client.host if connection.client else ""


async def context_getter(
    connection: HTTPConnection,
    response: Response,
    refresh_token: Annotated[str | None, Cookie()] = None,
    session: AsyncSession = Depends(get_session),
    current_user: UserResponse | None = Depends(get_current_user),
    attachment_service: AttachmentService = Depends(get_attachment_service),
    auth_service: AuthService = Depends(get_auth_service),
    chat_service: ChatService = Depends(get_chat_service),
    chat_participant_service: ChatParticipantService = Depends(
        get_chat_participant_service
    ),
    message_service: MessageService = Depends(get_message_service),
    notification_service: NotificationService = Depends(get_notification_service),
    event_service: EventService = Depends(get_event_service),
    password_reset_service: PasswordResetService = Depends(get_password_reset_service),
    presence_service: PresenceService = Depends(get_presence_service),
    queue_service: QueueService = Depends(get_queue_service),
    rate_limit_service: RateLimitService = Depends(get_rate_limit_service),
    roll_call_service: RollCallService = Depends(get_roll_call_service),
    stats_service: StatsService = Depends(get_stats_service),
    storage_service: StorageService = Depends(get_storage_service),
    university_group_service: UniversityGroupService = Depends(
        get_university_group_service
    ),
) -> Context | AuthorizedContext:
    context = Context(
        response=response,
        session=session,
        services=Services(
            attachment_service=attachment_service,
            auth_service=auth_service,
            chat_service=chat_service,
            chat_participant_service=chat_participant_service,
            message_service=message_service,
            notification_service=notification_service,
            event_service=event_service,
            password_reset_service=password_reset_service,
            presence_service=presence_service,
            queue_service=queue_service,
            rate_limit_service=rate_limit_service,
            roll_call_service=roll_call_service,
            schedule_service=ScheduleService(session),
            stats_service=stats_service,
            storage_service=storage_service,
            university_group_service=university_group_service,
        ),
        data_loaders=DataLoaders(
            attachments_by_message_id_loader=(
                build_attachments_by_message_id_loader(attachment_service)
            ),
            user_loader=build_users_loader(auth_service),
            chat_loader=build_chats_loader(chat_service),
            chat_participants_by_chat_id_loader=(
                build_chat_participants_by_chat_id_loader(chat_participant_service)
            ),
            last_message_by_chat_id_loader=build_last_message_by_chat_id_loader(
                message_service
            ),
            message_loader=build_messages_loader(message_service),
            presence_loader=build_presence_loader(presence_service),
            roll_call_by_message_id_loader=build_roll_call_by_message_id_loader(
                roll_call_service
            ),
            university_group_loader=build_university_groups_loader(
                university_group_service
            ),
        ),
        refresh_token=refresh_token,
        client_ip=_get_client_ip(connection),
    )
    if current_user is None:
        return context
    return AuthorizedContext.from_context(context=context, current_user=current_user)
