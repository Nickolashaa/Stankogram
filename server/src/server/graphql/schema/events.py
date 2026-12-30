from collections.abc import AsyncGenerator
from datetime import UTC, datetime

import strawberry

from ...database.connection import session_maker
from ...dependencies.auth import get_user_from_authorization
from ...services.auth import AuthService
from ...services.events.schemas import ServiceMessageEventSchema
from ..context import AppInfo
from ..types.events import Event, event_from_schema


async def _save_last_online(user_id: int) -> None:
    async with session_maker() as session:
        await AuthService(session).update(
            id=user_id,
            last_online_at=datetime.now(UTC),
        )
        await session.commit()


@strawberry.type
class EventSubscription:
    @strawberry.subscription
    async def events(
        info: AppInfo, include_service_messages: bool = False
    ) -> AsyncGenerator[Event, None]:
        connection_params = info.context.connection_params or {}
        user = await get_user_from_authorization(
            connection_params.get("Authorization"),
            info.context.services.auth_service,
        )
        if user is None:
            raise Exception("User is not authenticated")

        try:
            async with info.context.services.presence_service.track(user.id):
                async for event in info.context.services.event_service.listen(user.id):
                    if (
                        isinstance(event, ServiceMessageEventSchema)
                        and not include_service_messages
                    ):
                        continue
                    yield event_from_schema(event)
        finally:
            await _save_last_online(user.id)
