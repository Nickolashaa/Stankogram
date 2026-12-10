from datetime import date
from typing import Self

import strawberry

from ....services.stats.schemas import (
    AttachmentsStatsSchema,
    ChatActivitySchema,
    ChatsStatsSchema,
    DayCountSchema,
    MessagesStatsSchema,
    StatsSchema,
    UsersStatsSchema,
)
from ..chats import EChatType


@strawberry.type
class UsersStats:
    total: int
    students: int
    teachers: int
    blocked: int
    without_group: int
    online: int

    @classmethod
    def from_schema(cls, instance: UsersStatsSchema, online: int) -> Self:
        return cls(**instance.model_dump(), online=online)


@strawberry.type
class ChatsStats:
    public: int
    university: int
    private: int

    @classmethod
    def from_schema(cls, instance: ChatsStatsSchema) -> Self:
        return cls(**instance.model_dump())


@strawberry.type
class MessagesStats:
    total: int
    today: int
    week: int
    active_users_week: int

    @classmethod
    def from_schema(cls, instance: MessagesStatsSchema) -> Self:
        return cls(**instance.model_dump())


@strawberry.type
class AttachmentsStats:
    count: int
    total_size: float

    @classmethod
    def from_schema(cls, instance: AttachmentsStatsSchema) -> Self:
        return cls(count=instance.count, total_size=instance.total_size)


@strawberry.type
class DayCount:
    date: date
    count: int

    @classmethod
    def from_schema(cls, instance: DayCountSchema) -> Self:
        return cls(date=instance.date, count=instance.count)


@strawberry.type
class ChatActivity:
    chat_id: int
    type: EChatType
    title: str
    university_group_title: str | None
    messages: int

    @classmethod
    def from_schema(cls, instance: ChatActivitySchema) -> Self:
        return cls(
            chat_id=instance.chat_id,
            type=instance.type,
            title=instance.title,
            university_group_title=instance.university_group_title,
            messages=instance.messages,
        )


@strawberry.type
class AdminStats:
    users: UsersStats
    chats: ChatsStats
    messages: MessagesStats
    attachments: AttachmentsStats
    messages_by_day: list[DayCount]
    top_chats: list[ChatActivity]

    @classmethod
    def from_schema(cls, instance: StatsSchema, online: int) -> Self:
        return cls(
            users=UsersStats.from_schema(instance.users, online),
            chats=ChatsStats.from_schema(instance.chats),
            messages=MessagesStats.from_schema(instance.messages),
            attachments=AttachmentsStats.from_schema(instance.attachments),
            messages_by_day=[
                DayCount.from_schema(item) for item in instance.messages_by_day
            ],
            top_chats=[ChatActivity.from_schema(item) for item in instance.top_chats],
        )
