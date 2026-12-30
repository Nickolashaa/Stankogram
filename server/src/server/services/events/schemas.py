from typing import Annotated, Literal

from pydantic import Field

from ...enums.events import EventType
from ..base import Schema
from ..chats.participants.schemas import ChatParticipantResponse
from ..messages.schemas import MessageResponse, ServiceMessageResponse
from ..queues.schemas import QueueResponse
from ..roll_calls.schemas import RollCallResponse


class ServiceMessageEventSchema(Schema):
    type: Literal[EventType.SERVICE_MESSAGE] = EventType.SERVICE_MESSAGE
    message: ServiceMessageResponse


class MessageEventSchema(Schema):
    type: Literal[
        EventType.CREATE_MESSAGE,
        EventType.UPDATE_MESSAGE,
        EventType.DELETE_MESSAGE,
    ]
    message: MessageResponse


class ChatParticipantEventSchema(Schema):
    type: Literal[
        EventType.ADD_CHAT_PARTICIPANT,
        EventType.REMOVE_CHAT_PARTICIPANT,
    ]
    participant: ChatParticipantResponse


QueueEventType = Literal[
    EventType.CREATE_QUEUE,
    EventType.UPDATE_QUEUE,
    EventType.DELETE_QUEUE,
]


class QueueEventSchema(Schema):
    type: QueueEventType
    queue: QueueResponse


class RollCallEventSchema(Schema):
    type: Literal[EventType.UPDATE_ROLL_CALL]
    roll_call: RollCallResponse


AnyEventSchema = (
    ServiceMessageEventSchema
    | MessageEventSchema
    | ChatParticipantEventSchema
    | QueueEventSchema
    | RollCallEventSchema
)

EventSchema = Annotated[
    AnyEventSchema,
    Field(discriminator="type"),
]
