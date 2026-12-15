import os
from unittest.mock import AsyncMock, MagicMock

import pytest

# server.__init__ imports the application, settings and connection pools.
os.environ.update(
    POSTGRES_DB="stankogram_test",
    POSTGRES_USER="tester",
    POSTGRES_PASSWORD="test-only",
    JWT_SECRET_KEY="test-only-jwt-secret-key-for-stankogram",
    ENCRYPTION_KEY="MDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDAwMDA=",
    SMTP_LOGIN="test@example.com",
    SMTP_PASSWORD="test-only",
    SMTP_SERVER="smtp.invalid",
    APP_BASE_URL="https://test.invalid",
    S3_ENDPOINT_URL="https://s3.invalid",
    S3_ACCESS_KEY_ID="test-only",
    S3_SECRET_ACCESS_KEY="test-only",
    S3_BUCKET="test-bucket",
)


@pytest.fixture(autouse=True)
def smtp(monkeypatch):
    sender = AsyncMock()
    monkeypatch.setattr("aiosmtplib.send", sender)
    return sender


@pytest.fixture(autouse=True)
def s3(monkeypatch):
    client = AsyncMock()
    client.head_object.return_value = {"ContentLength": 12}
    session = MagicMock()
    session.client.return_value.__aenter__.return_value = client
    monkeypatch.setattr("aioboto3.Session", lambda: session)
    return client


@pytest.fixture(autouse=True)
def signer(monkeypatch):
    mock = MagicMock()
    mock.generate_presigned_url.side_effect = lambda action, Params, ExpiresIn: (
        f"https://s3.invalid/{action}/{Params['Key']}"
    )
    monkeypatch.setattr("server.services.storage.service._presigner", lambda: mock)
    return mock
