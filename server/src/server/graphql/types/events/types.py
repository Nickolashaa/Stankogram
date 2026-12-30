from typing import Annotated

import strawberry

from ....enums.events import EventType
from ....services.events.schemas import (
    ChatParticipantEventSchema,
    MessageEventSchema,
    QueueEventSchema,
    RollCallEventSchema,
    ServiceMessageEventSchema,
)
from ..chats import ChatParticipant
from ..messages import Message
from ..messages.types import ChatServiceMessage
from ..queues import Queue
from ..roll_calls import RollCall


@strawberry.type
class CreateMessage:
    message: Message


@strawberry.type
class UpdateMessage:
    message: Message


@strawberry.type
class DeleteMessage:
    message: Message


@strawberry.type
class AddChatParticipant:
    chat_id: int
    participant: ChatParticipant


@strawberry.type
class RemoveChatParticipant:
    user_id: int
    chat_id: int
    participant: ChatParticipant


@strawberry.type
class CreateQueue:
    queue: Queue


@strawberry.type
class UpdateQueue:
    queue: Queue


@strawberry.type
class DeleteQueue:
    queue: Queue


@strawberry.type
class UpdateRollCall:
    roll_call: RollCall


Event = Annotated[
    CreateMessage
    | UpdateMessage
    | DeleteMessage
    | AddChatParticipant
    | RemoveChatParticipant
    | CreateQueue
    | UpdateQueue
    | DeleteQueue
    | ChatServiceMessage
    | UpdateRollCall,
    strawberry.union("Event"),
]


def event_from_schema(
    instance: MessageEventSchema
    | ServiceMessageEventSchema
    | ChatParticipantEventSchema
    | QueueEventSchema
    | RollCallEventSchema,
) -> Event:
    if isinstance(instance, ServiceMessageEventSchema):
        return ChatServiceMessage.from_schema(instance.message)

    if isinstance(instance, RollCallEventSchema):
        return UpdateRollCall(roll_call=RollCall.from_schema(instance.roll_call))

    if isinstance(instance, QueueEventSchema):
        queue = Queue.from_schema(instance.queue)

        if instance.type == EventType.CREATE_QUEUE:
            return CreateQueue(queue=queue)

        if instance.type == EventType.UPDATE_QUEUE:
            return UpdateQueue(queue=queue)

        return DeleteQueue(queue=queue)

    if isinstance(instance, ChatParticipantEventSchema):
        participant = ChatParticipant.from_schema(instance.participant)

        if instance.type == EventType.ADD_CHAT_PARTICIPANT:
            return AddChatParticipant(
                chat_id=instance.participant.chat_id,
                participant=participant,
            )

        return RemoveChatParticipant(
            user_id=instance.participant.user_id,
            chat_id=instance.participant.chat_id,
            participant=participant,
        )

    message = Message.from_schema(instance.message)

    match instance.type:
        case EventType.CREATE_MESSAGE:
            return CreateMessage(message=message)
        case EventType.UPDATE_MESSAGE:
            return UpdateMessage(message=message)
        case EventType.DELETE_MESSAGE:
            return DeleteMessage(message=message)
