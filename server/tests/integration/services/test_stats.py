from datetime import UTC, date, datetime, timedelta
from unittest.mock import AsyncMock

from sqlalchemy import update

from server.database.models.messages import Message
from server.enums.users import UserRole
from server.services.attachments import AttachmentService
from server.services.stats import StatsService


async def test_empty_stats_and_timezone_fallback(db):
    service = StatsService(db)
    assert await service.resolve_timezone("Europe/Moscow") == "Europe/Moscow"
    assert await service.resolve_timezone("not/a-zone") == "UTC"
    stats = await service.get("UTC", 3)
    assert (
        stats.users.total == stats.messages.total == stats.attachments.total_size == 0
    )
    assert stats.top_chats == []
    assert [item.count for item in stats.messages_by_day] == [0, 0, 0]


async def test_local_midnight_week_and_top_chats(db, make, monkeypatch):
    service = StatsService(db)
    monkeypatch.setattr(
        service, "_local_today", AsyncMock(return_value=date(2026, 1, 9))
    )
    midnight = datetime(2026, 1, 8, 21, tzinfo=UTC)
    group = await make.group()
    student = await make.user(group=group)
    teacher = await make.user(role=UserRole.TEACHER, is_blocked=True)
    public, private = await make.chat(), await make.chat(private=True)
    university = await make.chat(group=group)
    for chat, user, delta in [
        (public, student, timedelta()),
        (private, teacher, timedelta(seconds=1)),
        (public, student, timedelta(days=6)),
        (public, teacher, timedelta(days=6, seconds=1)),
        (university, student, timedelta(days=1)),
    ]:
        msg = await make.message(chat, user)
        await db.execute(
            update(Message)
            .where(Message.id == msg.id)
            .values(created_at=midnight - delta)
        )

    attachment = await make.attachment(university, student)
    await make.attachment(university, student)
    await AttachmentService(db).attach([attachment.id], msg.id, {attachment.id: 100})
    stats = await service.get("Europe/Moscow", 7)
    assert stats.users.model_dump() == dict(
        total=2, students=1, teachers=1, blocked=1, without_group=1
    )
    assert await service.active_user_ids() == [student.id]
    assert stats.chats.model_dump() == dict(public=1, private=1, university=1)
    assert stats.messages.model_dump() == dict(
        total=5, today=1, week=4, active_users_week=2
    )
    assert [d.count for d in stats.messages_by_day] == [1, 0, 0, 0, 0, 2, 1]
    assert [(c.chat_id, c.messages) for c in stats.top_chats] == [
        (public.id, 2),
        (university.id, 1),
    ]
    assert stats.top_chats[1].university_group_title == group.title
    assert stats.attachments.model_dump() == dict(count=1, total_size=100)
    assert (await service.get("UTC", 7)).messages.today == 0
