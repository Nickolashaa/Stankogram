from datetime import UTC, datetime, timedelta, timezone
from unittest.mock import Mock

import pytest

from server.services.exceptions import InvalidInput, ObjectAlreadyExists, ObjectNotFound
from server.services.queues import QueueService
from server.services.roll_calls import RollCallService


async def test_normalize_positions_on_move_leave_and_transfer(db, make):
    service = QueueService(db)
    group = await make.group()
    queue, other = await make.queue(group), await make.queue(group)
    first, second, third = [await make.user(group=group) for _ in range(3)]
    for user in (first, second, third):
        await service.join(queue.id, user.id)
    await service.join(other.id, first.id)

    def order(result, *users):
        assert [(member.position, member.user_id) for member in result.members] == [
            (i, user.id) for i, user in enumerate(users)
        ]

    order(await service.move(queue.id, third.id, -2), third, first, second)
    order(await service.move(queue.id, third.id, 99), first, second, third)
    order(await service.move(queue.id, second.id, 1), first, second, third)
    order(await service.leave(queue.id, second.id), first, third)
    assert not await service.remove_user(first.id, university_group_id=-1)
    assert len(await service.remove_user(first.id, group.id)) == 2
    order(await service.get(queue.id), third)
    order(await service.get(other.id))


async def test_join_failure_preserves_membership(db, make):
    service = QueueService(db)
    group = await make.group()
    queue = await make.queue(group)
    member = await make.user(group=group)
    outsider = await make.user(group=await make.group())
    initial = await service.join(queue.id, member.id)
    await db.commit()
    with pytest.raises(InvalidInput):
        await service.join(queue.id, outsider.id)
    with pytest.raises(ObjectNotFound):
        await service.leave(queue.id, outsider.id)
    with pytest.raises(ObjectAlreadyExists):
        await service.join(queue.id, member.id)
    await db.rollback()
    assert await service.get(queue.id) == initial


async def test_roll_call_deadline_and_timezone(db, make, monkeypatch):
    service = RollCallService(db)
    user = await make.user()
    message = await make.message(await make.chat(), user)
    now = datetime(2026, 1, 1, 21, tzinfo=UTC)
    clock = Mock()
    clock.now.return_value = now
    monkeypatch.setattr("server.services.roll_calls.service.datetime", clock)
    for deadline in (now.replace(tzinfo=None), now, now - timedelta(seconds=1)):
        with pytest.raises(InvalidInput):
            await service.create(message.id, deadline)
    assert await service.get_list([message.id]) == []
    future = now + timedelta(seconds=1)
    call = await service.create(
        message.id, future.astimezone(timezone(timedelta(hours=3)))
    )
    assert call.deadline == future
    marked = await service.mark(call.id, user.id)
    assert marked.marks[0].user_id == user.id
    clock.now.return_value = future
    for action in (service.mark, service.unmark):
        with pytest.raises(InvalidInput, match="closed"):
            await action(call.id, user.id)
    assert (await service.get(call.id)).marks == marked.marks
