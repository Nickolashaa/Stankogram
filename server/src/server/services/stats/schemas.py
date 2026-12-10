from datetime import date

from ...enums.chats import ChatType
from ..base import Schema


class UsersStatsSchema(Schema):
    total: int
    students: int
    teachers: int
    blocked: int
    without_group: int


class ChatsStatsSchema(Schema):
    public: int
    university: int
    private: int


class MessagesStatsSchema(Schema):
    total: int
    today: int
    week: int
    active_users_week: int


class AttachmentsStatsSchema(Schema):
    count: int
    total_size: int


class DayCountSchema(Schema):
    date: date
    count: int


class ChatActivitySchema(Schema):
    chat_id: int
    type: ChatType
    title: str
    university_group_title: str | None
    messages: int


class StatsSchema(Schema):
    users: UsersStatsSchema
    chats: ChatsStatsSchema
    messages: MessagesStatsSchema
    attachments: AttachmentsStatsSchema
    messages_by_day: list[DayCountSchema]
    top_chats: list[ChatActivitySchema]
