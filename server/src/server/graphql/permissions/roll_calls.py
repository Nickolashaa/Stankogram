from typing import Any

from strawberry.permission import BasePermission

from ...services.exceptions import ObjectNotFound
from ..context import AuthorizedAppInfo


class IsRollCallChatParticipant(BasePermission):
    message = "User is not roll call chat participant"

    async def has_permission(
        self, source: Any, info: AuthorizedAppInfo, **kwargs: Any
    ) -> bool:
        try:
            roll_call = await info.context.services.roll_call_service.get(
                kwargs["roll_call_id"]
            )
        except ObjectNotFound:
            return False

        link = await info.context.services.chat_participant_service.get_or_none(
            chat_id=roll_call.chat_id, user_id=info.context.current_user.id
        )

        return link is not None
