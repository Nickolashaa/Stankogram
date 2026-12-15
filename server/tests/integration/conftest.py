import os
import subprocess
import sys

import pytest
from redis.asyncio import Redis
from sqlalchemy import text
from sqlalchemy.ext.asyncio import async_sessionmaker

from server.database.connection import Base, engine, session_maker
from tests.factories import Factory


@pytest.fixture(scope="session", autouse=True)
def migrated_database():
    if os.getenv("STANKOGRAM_TEST_CONTAINER") != "1" or (
        engine.url.host,
        engine.url.database,
        engine.url.username,
    ) != ("database", "stankogram_test", "tester"):
        pytest.fail("Run integration tests with docker-compose.test.yaml")
    subprocess.run([sys.executable, "-m", "alembic", "upgrade", "head"], check=True)


@pytest.fixture(scope="session", autouse=True)
async def connections(migrated_database):
    async with Redis.from_url(
        "redis://:test-only@redis:6379/15", decode_responses=True
    ) as client:
        try:
            yield client
        finally:
            await engine.dispose()


@pytest.fixture(autouse=True)
async def redis(connections, monkeypatch):
    monkeypatch.setattr("server.dependencies.redis.redis_client", connections)
    await connections.flushdb()
    try:
        yield connections
    finally:
        await connections.flushdb()


@pytest.fixture
async def db(request, monkeypatch):
    if request.node.get_closest_marker("independent_connections"):
        try:
            async with session_maker() as session:
                yield session
        finally:
            tables = ", ".join(Base.metadata.tables)
            async with engine.begin() as conn:
                await conn.execute(text(f"TRUNCATE {tables} RESTART IDENTITY"))
        return

    async with engine.connect() as conn:
        transaction = await conn.begin()
        try:
            # Keep the application dependency and its per-request close/rollback.
            sessions = async_sessionmaker(
                conn, expire_on_commit=False, join_transaction_mode="create_savepoint"
            )
            monkeypatch.setattr("server.dependencies.session.session_maker", sessions)
            async with sessions() as session:
                yield session
        finally:
            await transaction.rollback()


@pytest.fixture
def make(db):
    return Factory(db)
