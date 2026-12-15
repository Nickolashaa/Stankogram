from datetime import UTC, datetime, timedelta

import pytest

from server.config import settings
from server.enums.rate_limit import RateLimitScope
from server.services.auth import AuthService
from server.services.auth.schemas import JWTPayload
from server.services.rate_limit import RateLimitService
from tests.factories import PASSWORD
from tests.helpers.graphql import access_token


async def test_public_health(api):
    assert await api.query("health") == 200


@pytest.mark.parametrize(
    "reason", ["missing", "invalid", "access", "expired", "blocked", "deleted"]
)
async def test_refresh_rejections(api, make, reason):
    user = await make.user(is_blocked=reason == "blocked")
    token = AuthService.generate_jwts(user.id, False).refresh_token
    if reason == "expired":
        claims = JWTPayload.from_token(token)
        claims.exp = datetime.now(UTC) - timedelta(days=1)
        token = claims.generate_token()
    if reason == "invalid":
        token = "invalid"
    if reason == "access":
        token = access_token(user)
    if reason == "deleted":
        await AuthService(make.db).delete(user.id)
    if reason != "missing":
        api.client.cookies.set(
            "refresh_token", token, path="/api", domain="test.invalid"
        )
    error = (
        "ObjectNotFoundError"
        if reason in ("missing", "deleted")
        else "UnauthorizedError"
    )
    await api.mutate("refresh {__typename}", expect=error)


async def test_logout_without_valid_cookie_is_idempotent(api):
    api.client.cookies.set("refresh_token", "bad", path="/api", domain="test.invalid")
    for _ in range(2):
        assert await api.mutate("logout") is None
        assert "refresh_token" not in api.client.cookies


async def test_login_counts_ip_and_email_and_resets_email(api, make, redis):
    user = await make.user()
    api.client.headers["X-Forwarded-For"] = "192.0.2.1, 192.0.2.2"
    await api.login(user.email, "wrong", "ObjectNotFoundError")
    email = f"rate:login_email:{user.email}"
    assert await redis.zcard(email) == 1
    assert await redis.zcard("rate:login_ip:192.0.2.2") == 1
    await api.login(user.email, PASSWORD)
    assert not await redis.exists(email)
    assert await redis.zcard("rate:login_ip:192.0.2.2") == 1


async def test_email_limit_ignores_case(api, redis):
    for _ in range(settings.LOGIN_MAX_ATTEMPTS_PER_EMAIL):
        await api.login("missing@example.com", "wrong", "ObjectNotFoundError")
    error = await api.login("MISSING@example.com", "wrong", "TooManyRequestsError")
    assert "мин" in error["message"]
    assert "refresh_token" not in api.client.cookies


@pytest.mark.parametrize(
    "scope,limit,operation",
    [
        (
            RateLimitScope.LOGIN_IP,
            settings.LOGIN_MAX_ATTEMPTS_PER_IP,
            'login(input:{email:"a@example.com",password:"bad"})',
        ),
        (
            RateLimitScope.PASSWORD_RESET_REQUEST,
            settings.PASSWORD_RESET_REQUEST_MAX_PER_IP,
            'userResetPasswordRequest(email:"a@example.com")',
        ),
        (
            RateLimitScope.PASSWORD_RESET_CONFIRM,
            settings.PASSWORD_RESET_CONFIRM_MAX_PER_IP,
            'userResetPasswordConfirm(id:1,code:"123456")',
        ),
    ],
)
async def test_per_ip_limits(api, redis, smtp, scope, limit, operation):
    for _ in range(limit):
        await RateLimitService(redis).hit(scope, "127.0.0.1")
    await api.mutate(operation + " {__typename}", expect="TooManyRequestsError")
    smtp.assert_not_awaited()


async def test_block_and_unblock_disable_existing_session(api, make):
    admin, user = await make.admin(), await make.user()
    token = access_token(user)
    await api.mutate(
        f"userBlock(id:{admin.id}) {{__typename}}", admin, expect="InvalidInputError"
    )
    for action, blocked in [("userBlock", True), ("userUnblock", False)]:
        result = await api.mutate(
            f"{action}(id:{user.id})" + " {__typename ... on User {isBlocked}}",
            admin,
            expect="User",
        )
        assert result["isBlocked"] is blocked
        assert (await AuthService(make.db).get(user.id)).is_blocked is blocked
        if blocked:
            await api.query("me {__typename}", token, error="not authenticated")
            await api.login(user.email, PASSWORD, "UnauthorizedError")
        else:
            await api.query("me {__typename}", token, expect="User")


@pytest.mark.parametrize("operation", ["userBlock", "userUnblock", "userResetPassword"])
async def test_missing_user(api, make, operation):
    await api.mutate(
        f"{operation}(id:-1) {{__typename}}",
        await make.admin(),
        expect="ObjectNotFoundError",
    )


async def test_admin_resets_password_and_deletes_user(api, make, s3):
    admin, user = await make.admin(), await make.user()
    public = await make.chat()
    private = await make.chat(private=True)
    for chat in [public, private]:
        await make.participant(chat, user)
    await make.participant(private, admin)
    file = await make.attachment(private, admin)
    reset = await api.mutate(
        f"userResetPassword(id:{user.id})"
        + " {__typename ... on CreatedUser {password}}",
        admin,
        expect="CreatedUser",
    )
    await api.login(user.email, PASSWORD, "ObjectNotFoundError")
    await api.login(user.email, reset["password"])
    assert await api.mutate(f"userDelete(id:{user.id})", admin) is None
    assert await AuthService(make.db).count(ids=[user.id]) == 0
    assert await make.chats.count() == 0
    assert {c.kwargs["Key"] for c in s3.delete_object.await_args_list} == {
        file.key,
        f"avatars/{user.id}.jpg",
        f"chats/{private.id}/avatar.jpg",
        f"chats/{public.id}/avatar.jpg",
    }


async def test_users_filters_pagination_and_nested_fields(api, make):
    admin = await make.admin()
    group = await make.group()
    await make.user(group=group)
    second = await make.user(group=group)
    other = await make.user()
    page = await api.query(
        """users(filters:{role:STUDENT, isAdmin:false, isBlocked:false,
           searchQuery:"SMITH", universityGroupId:$id},pagination:{limit:1,offset:1}) {
            __typename count users {id isOnline universityGroup {title}}
        }""",
        admin,
        declare="($id:Int!)",
        variables={"id": group.id},
        expect="UsersMeta",
    )
    assert page["count"] == 2
    assert page["users"] == [
        dict(id=second.id, isOnline=False, universityGroup={"title": group.title})
    ]
    result = await api.query(
        "users(filters:{universityGroupId:null}) {users {id}}", other
    )
    assert result["users"] == [{"id": admin.id}, {"id": other.id}]
