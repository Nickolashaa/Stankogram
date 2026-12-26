from datetime import date, timedelta

from sqlalchemy import DateTime, cast, distinct, func, select, text
from sqlalchemy.sql.elements import ColumnElement

from ...database.models.attachments import Attachment
from ...database.models.auth import Student, User
from ...database.models.chats import Chat
from ...database.models.messages import Message
from ...database.models.universities import UniversityGroup
from ...enums.chats import ChatType
from ...enums.users import UserRole
from ..base import BaseService
from .schemas import (
    AttachmentsStatsSchema,
    ChatActivitySchema,
    ChatsStatsSchema,
    DayCountSchema,
    MessagesStatsSchema,
    StatsSchema,
    UsersStatsSchema,
)

DEFAULT_TIMEZONE = "UTC"
WEEK_DAYS = 7
TOP_CHATS_LIMIT = 5


class StatsService(BaseService):
    async def resolve_timezone(self, timezone: str) -> str:
        stmt = text(
            "SELECT EXISTS (SELECT 1 FROM pg_timezone_names WHERE name = :name)"
        ).bindparams(name=timezone)
        res = await self._execute(stmt)

        return timezone if res.scalar_one() else DEFAULT_TIMEZONE

    @staticmethod
    def _local_midnight(timezone: str, day: date) -> ColumnElement[DateTime]:
        return func.timezone(timezone, cast(day, DateTime))

    async def _local_today(self, timezone: str) -> date:
        res = await self._execute(
            select(func.date(func.timezone(timezone, func.now())))
        )

        return res.scalar_one()

    async def _users(self) -> UsersStatsSchema:
        stmt = (
            select(
                func.count(),
                func.count().filter(User.role == UserRole.STUDENT),
                func.count().filter(User.role == UserRole.TEACHER),
                func.count().filter(User.is_blocked.is_(True)),
                func.count().filter(Student.university_group_id.is_(None)),
            )
            .select_from(User)
            .outerjoin(User.student)
        )
        total, students, teachers, blocked, without_group = (
            await self._execute(stmt)
        ).one()

        return UsersStatsSchema(
            total=total,
            students=students,
            teachers=teachers,
            blocked=blocked,
            without_group=without_group,
        )

    async def _chats(self) -> ChatsStatsSchema:
        stmt = select(Chat.type, func.count()).group_by(Chat.type)
        counts = {chat_type: count for chat_type, count in await self._execute(stmt)}

        return ChatsStatsSchema(
            public=counts.get(ChatType.PUBLIC, 0),
            university=counts.get(ChatType.UNIVERSITY, 0),
            private=counts.get(ChatType.PRIVATE, 0),
        )

    async def _messages(self, timezone: str, today: date) -> MessagesStatsSchema:
        today_start = self._local_midnight(timezone, today)
        week_start = self._local_midnight(
            timezone, today - timedelta(days=WEEK_DAYS - 1)
        )

        stmt = select(
            func.count(),
            func.count().filter(Message.created_at >= today_start),
            func.count().filter(Message.created_at >= week_start),
            func.count(distinct(Message.user_id)).filter(
                Message.created_at >= week_start
            ),
        ).select_from(Message)
        total, today_count, week, active_users_week = (await self._execute(stmt)).one()

        return MessagesStatsSchema(
            total=total,
            today=today_count,
            week=week,
            active_users_week=active_users_week,
        )

    async def _attachments(self) -> AttachmentsStatsSchema:
        stmt = select(
            func.count(),
            func.coalesce(func.sum(Attachment.size), 0),
        ).where(Attachment.message_id.is_not(None))
        count, total_size = (await self._execute(stmt)).one()

        return AttachmentsStatsSchema(count=count, total_size=total_size)

    async def _messages_by_day(
        self, timezone: str, today: date, days: int
    ) -> list[DayCountSchema]:
        first_day = today - timedelta(days=days - 1)
        local_day = func.date(func.timezone(timezone, Message.created_at)).label("day")

        stmt = (
            select(local_day, func.count())
            .where(Message.created_at >= self._local_midnight(timezone, first_day))
            .group_by(local_day)
        )
        counts = {day: count for day, count in await self._execute(stmt)}

        return [
            DayCountSchema(date=day, count=counts.get(day, 0))
            for day in (first_day + timedelta(days=offset) for offset in range(days))
        ]

    async def _top_chats(self, timezone: str, today: date) -> list[ChatActivitySchema]:
        week_start = self._local_midnight(
            timezone, today - timedelta(days=WEEK_DAYS - 1)
        )
        messages = func.count(Message.id).label("messages")

        stmt = (
            select(Chat.id, Chat.type, Chat.title, UniversityGroup.title, messages)
            .join(Message, Message.chat_id == Chat.id)
            .outerjoin(UniversityGroup, UniversityGroup.id == Chat.university_group_id)
            .where(Message.created_at >= week_start, Chat.type != ChatType.PRIVATE)
            .group_by(Chat.id, UniversityGroup.title)
            .order_by(messages.desc(), Chat.id)
            .limit(TOP_CHATS_LIMIT)
        )

        return [
            ChatActivitySchema(
                chat_id=chat_id,
                type=chat_type,
                title=title or "",
                university_group_title=university_group_title,
                messages=count,
            )
            for chat_id, chat_type, title, university_group_title, count in (
                await self._execute(stmt)
            )
        ]

    async def get(self, timezone: str, days: int) -> StatsSchema:
        today = await self._local_today(timezone)

        return StatsSchema(
            users=await self._users(),
            chats=await self._chats(),
            messages=await self._messages(timezone, today),
            attachments=await self._attachments(),
            messages_by_day=await self._messages_by_day(timezone, today, days),
            top_chats=await self._top_chats(timezone, today),
        )

    async def active_user_ids(self) -> list[int]:
        res = await self._execute(select(User.id).where(User.is_blocked.is_(False)))

        return list(res.scalars().all())
