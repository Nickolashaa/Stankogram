from collections.abc import Awaitable

import strawberry

from ....enums.events import EventType, ServiceKind
from ....services.events.schemas import RollCallEventSchema
from ....services.exceptions import InvalidInput, ObjectAlreadyExists, ObjectNotFound
from ....services.roll_calls.schemas import RollCallResponse
from ...context import AuthorizedAppInfo
from ...permissions.auth import IsAuthenticated
from ...permissions.roll_calls import IsRollCallChatParticipant
from ...types.errors import (
    InvalidInputError,
    ObjectAlreadyExistsError,
    ObjectNotFoundError,
)
from ...types.roll_calls import RollCall

RollCallResult = (
    RollCall | InvalidInputError | ObjectNotFoundError | ObjectAlreadyExistsError
)


async def _apply(
    info: AuthorizedAppInfo,
    kind: ServiceKind,
    action: Awaitable[RollCallResponse],
) -> RollCallResult:
    try:
        instance = await action
        history = info.context.history()
        await history.record(
            instance.chat_id,
            kind,
            message_id=instance.message_id,
            roll_call_id=instance.id,
        )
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

    participants = await info.context.services.chat_participant_service.get_list(
        chat_id=instance.chat_id
    )
    await info.context.services.event_service.publish(
        [participant.user_id for participant in participants],
        RollCallEventSchema(type=EventType.UPDATE_ROLL_CALL, roll_call=instance),
    )

    return RollCall.from_schema(instance)


@strawberry.type
class RollCallMutation:
    @strawberry.mutation(
        permission_classes=[IsAuthenticated, IsRollCallChatParticipant]
    )
    async def mark_roll_call(
        self,
        info: AuthorizedAppInfo,
        roll_call_id: int,
    ) -> RollCallResult:
        return await _apply(
            info,
            ServiceKind.ROLL_CALL_MARKED,
            info.context.services.roll_call_service.mark(
                id=roll_call_id, user_id=info.context.current_user.id
            ),
        )

    @strawberry.mutation(
        permission_classes=[IsAuthenticated, IsRollCallChatParticipant]
    )
    async def unmark_roll_call(
        self,
        info: AuthorizedAppInfo,
        roll_call_id: int,
    ) -> RollCallResult:
        return await _apply(
            info,
            ServiceKind.ROLL_CALL_UNMARKED,
            info.context.services.roll_call_service.unmark(
                id=roll_call_id, user_id=info.context.current_user.id
            ),
        )
