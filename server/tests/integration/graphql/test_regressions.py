import pytest

from server.services.auth import AuthService


@pytest.mark.parametrize("operation", ["refresh", "logout"])
async def test_used_refresh_token_cannot_be_replayed(api, make, operation):
    user = await make.user()
    token = AuthService.generate_jwts(user.id, False).refresh_token
    cookies = api.client.cookies
    cookies.set("refresh_token", token, domain="test.invalid", path="/api")
    if operation == "refresh":
        await api.mutate("refresh {__typename}", expect="JWTs")
    else:
        await api.mutate("logout")
    cookies.set("refresh_token", token, domain="test.invalid", path="/api")
    await api.mutate("refresh {__typename}", expect="UnauthorizedError")
