from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock

import pytest

from server.dependencies.auth import get_user_from_authorization
from server.graphql.permissions.auth import IsAdmin, IsAuthenticated
from server.services.exceptions import ObjectNotFound, Unauthorized


@pytest.mark.parametrize("admin", [None, False, True])
def test_authentication_and_admin_are_distinct(admin):
    info = MagicMock()
    info.context = SimpleNamespace()
    if admin is not None:
        info.context.current_user = SimpleNamespace(is_admin=admin)
    assert IsAuthenticated().has_permission(None, info) is (admin is not None)
    assert IsAdmin().has_permission(None, info) is (admin is True)


@pytest.mark.parametrize("header", [None, "", "Basic token", "Bearer", "Bearer "])
async def test_invalid_headers_do_not_hit_database(header):
    service = AsyncMock()
    assert await get_user_from_authorization(header, service) is None
    service.get_from_token.assert_not_awaited()


@pytest.mark.parametrize("error", [ObjectNotFound, Unauthorized])
async def test_unavailable_user_is_unauthenticated(error):
    service = AsyncMock()
    service.get_from_token.side_effect = error("unavailable")
    assert await get_user_from_authorization("bEaReR token", service) is None
    service.get_from_token.assert_awaited_once_with("token")
