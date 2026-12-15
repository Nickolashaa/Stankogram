import asyncio
from contextlib import aclosing
from unittest.mock import Mock

import pytest

from server.config import settings
from server.dependencies.encryption import get_fernet
from server.enums.events import EventType
from server.enums.rate_limit import RateLimitScope
from server.services.events import EventService
from server.services.events.schemas import MessageEventSchema
from server.services.password_reset import PasswordResetService
from server.services.presence import PresenceService
from server.services.rate_limit import RateLimitService
from tests.helpers.redis import wait_for_listener


@pytest.mark.parametrize(
    "scope,limit,minutes",
    [
        (
            RateLimitScope.LOGIN_EMAIL,
            settings.LOGIN_MAX_ATTEMPTS_PER_EMAIL,
            settings.LOGIN_ATTEMPTS_WINDOW_MINUTES,
        ),
        (
            RateLimitScope.LOGIN_IP,
            settings.LOGIN_MAX_ATTEMPTS_PER_IP,
            settings.LOGIN_ATTEMPTS_WINDOW_MINUTES,
        ),
        (
            RateLimitScope.PASSWORD_RESET_REQUEST,
            settings.PASSWORD_RESET_REQUEST_MAX_PER_IP,
            settings.PASSWORD_RESET_REQUEST_WINDOW_MINUTES,
        ),
        (
            RateLimitScope.PASSWORD_RESET_CONFIRM,
            settings.PASSWORD_RESET_CONFIRM_MAX_PER_IP,
            settings.PASSWORD_RESET_CONFIRM_WINDOW_MINUTES,
        ),
    ],
)
async def test_rate_window_retry_and_reset(redis, monkeypatch, scope, limit, minutes):
    clock = Mock(return_value=10000)
    monkeypatch.setattr("server.services.rate_limit.service.time", clock)
    service = RateLimitService(redis)
    key = "a@example.com" if scope == RateLimitScope.LOGIN_EMAIL else "192.0.2.1"
    for _ in range(limit):
        assert not await service.is_blocked(scope, key)
        await service.hit(scope, key)
    assert await service.is_blocked(scope, key)
    assert not await service.is_blocked(scope, "other")
    window = minutes * 60
    assert 0 < await redis.ttl(f"rate:{scope}:{key}") <= window
    clock.return_value += window - 1
    assert await service.retry_after_seconds(scope, key) == 1
    clock.return_value += 2
    assert not await service.is_blocked(scope, key)
    assert await service.retry_after_seconds(scope, key) == 0
    await service.hit(scope, key)
    assert await service.retry_after_seconds(scope, key) == window
    await service.reset(scope, key)
    assert await service.retry_after_seconds(scope, key) == 0


async def test_code_attempt_limit_and_expiry(redis):
    codes = PasswordResetService(redis)
    await codes.store(1, "123456")
    assert await codes.in_cooldown(1)
    assert not await codes.in_cooldown(2)
    assert (
        0
        < await redis.ttl("password_reset:1")
        <= settings.PASSWORD_RESET_CODE_EXP_MINUTES * 60
    )
    assert (
        0
        < await redis.ttl("password_reset_cooldown:1")
        <= settings.PASSWORD_RESET_REQUEST_COOLDOWN_SECONDS
    )
    for _ in range(settings.PASSWORD_RESET_CODE_MAX_ATTEMPTS):
        assert not await codes.verify(1, "wrong")
    assert not await codes.verify(1, "123456")
    await codes.store(1, "234567")
    await redis.expire("password_reset:1", 0)
    assert not await codes.verify(1, "234567")
    await codes.store(1, "345678")
    assert await codes.verify(1, "345678")
    assert not await codes.verify(1, "345678")


async def test_presence_tracks_connections_independently(redis, monkeypatch):
    clock = Mock(return_value=1000)
    monkeypatch.setattr("server.services.presence.service.time", clock)
    service = PresenceService(redis)
    async with service.track(1):
        async with service.track(1):
            assert await redis.zcard("presence:1") == 2
            assert await service.are_online([2, 1, 1]) == [False, True, True]
        assert await redis.zcard("presence:1") == 1
        assert 0 < await redis.ttl("presence:1") <= settings.PRESENCE_TTL_SECONDS * 2
        clock.return_value += settings.PRESENCE_TTL_SECONDS + 1
        assert await service.are_online([1]) == [False]
    assert not await redis.exists("presence:1")


async def test_heartbeat_renews_presence_and_is_cancelled(redis, monkeypatch):
    clock = Mock(return_value=1000)
    monkeypatch.setattr("server.services.presence.service.time", clock)
    monkeypatch.setattr(settings, "PRESENCE_HEARTBEAT_SECONDS", 0.01)
    service = PresenceService(redis)
    async with service.track(1):
        clock.return_value += settings.PRESENCE_TTL_SECONDS + 1
        async with asyncio.timeout(3):
            while not (await service.are_online([1]))[0]:
                await asyncio.sleep(0.01)
    assert await service.are_online([1]) == [False]


async def test_events_are_encrypted_and_scoped_to_recipients(redis, make):
    fernet = get_fernet()
    service = EventService(redis, fernet)
    message = await make.message(await make.chat(), await make.user(), "secret message")
    event = MessageEventSchema(type=EventType.CREATE_MESSAGE, message=message)
    async with redis.pubsub() as wire, aclosing(service.listen(11)) as stream:
        await wire.subscribe("events:12", "events:13")
        for _ in range(2):
            assert (await wire.get_message(timeout=2))["type"] == "subscribe"
        async with asyncio.timeout(5), asyncio.TaskGroup() as tasks:
            received = tasks.create_task(anext(stream))
            await wait_for_listener(redis, 11)
            await service.publish([11, 12], event)
            packet = await wire.get_message(timeout=2)
            assert packet["channel"] == "events:12"
            assert message.text not in packet["data"]
            assert (
                MessageEventSchema.model_validate_json(fernet.decrypt(packet["data"]))
                == event
            )
            assert await wire.get_message(timeout=0.05) is None
        assert received.result() == event
