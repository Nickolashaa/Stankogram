import pytest
from httpx import ASGITransport, AsyncClient

from server.app import app
from tests.helpers.graphql import GraphQL


@pytest.fixture
async def api(db):
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="https://test.invalid"
    ) as client:
        yield GraphQL(client)
