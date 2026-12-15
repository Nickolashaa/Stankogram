from datetime import UTC, datetime, timedelta
from unittest.mock import Mock
from uuid import UUID

import jwt
import pytest

from server.config import settings
from server.services.auth import AuthService
from server.services.auth.schemas import JWTPayload
from server.services.exceptions import InvalidInput, Unauthorized


@pytest.mark.parametrize("admin", [True, False])
def test_token_claims_and_lifetimes(monkeypatch, admin):
    now = datetime.now(UTC).replace(microsecond=0)
    clock = Mock()
    clock.now.return_value = now
    monkeypatch.setattr("server.services.auth.service.datetime", clock)
    pair = AuthService.generate_jwts(42, admin)
    access = JWTPayload.from_token(pair.access_token)
    refresh = JWTPayload.from_token(pair.refresh_token)

    assert access.id == refresh.id == 42
    assert access.is_admin is refresh.is_admin is admin
    assert UUID(access.jti) != UUID(refresh.jti)
    assert (access.type, refresh.type) == ("access", "refresh")
    assert access.exp == now + timedelta(minutes=settings.JWT_ACCESS_EXP_MINUTES)
    assert refresh.exp == now + timedelta(days=settings.JWT_REFRESH_EXP_DAYS)


@pytest.mark.parametrize("reason", ["expired", "invalid signature", "refresh"])
async def test_invalid_access_token_rejected_before_lookup(reason):
    session = Mock()
    pair = AuthService.generate_jwts(42, False)
    payload = JWTPayload.from_token(pair.access_token)
    if reason == "expired":
        payload.exp = datetime.now(UTC) - timedelta(seconds=1)
        token = payload.generate_token()
        with pytest.raises(jwt.ExpiredSignatureError):
            JWTPayload.from_token(token)
    elif reason == "invalid signature":
        token = jwt.encode(payload.model_dump(), "x" * 32, algorithm="HS256")
    else:
        token = pair.refresh_token
    with pytest.raises(Unauthorized):
        await AuthService(session).get_from_token(token)
    session.execute.assert_not_called()


def test_reset_credentials_and_email_templates():
    code = AuthService._generate_password_reset_code()
    assert len(code) == settings.PASSWORD_RESET_CODE_LEN and code.isdecimal()
    assert f"id=13&code={code}" in AuthService._generate_password_reset_email(13, code)
    password = AuthService._generate_password()
    assert password.isalnum() and len(password) == settings.PASSWORD_LEN
    body = AuthService._generate_password_reset_confirm_email("a@example.com", password)
    assert "a@example.com" in body and password in body


@pytest.mark.parametrize("body", [b"", b"PNG", b"\xff\xd8", b"\xff\xd8\xff1234"])
def test_avatar_rejects_bad_signature_or_size(monkeypatch, body):
    monkeypatch.setattr(settings, "AVATAR_MAX_SIZE", 6)
    with pytest.raises(InvalidInput):
        AuthService.validate_avatar(body)


def test_avatar_size_inclusive():
    AuthService.validate_avatar(b"\xff\xd8\xff" + bytes(settings.AVATAR_MAX_SIZE - 3))
    assert AuthService.avatar_key(4) == "avatars/4.jpg"
