from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    POSTGRES_DB: str = Field(min_length=1)
    POSTGRES_USER: str = Field(min_length=1)
    POSTGRES_PASSWORD: str = Field(min_length=1)

    LIMIT: int = 10
    OFFSET: int = 0

    PASSWORD_LEN: int = 8
    PASSWORD_RESET_CODE_LEN: int = 6
    PASSWORD_RESET_CODE_EXP_MINUTES: int = 10
    PASSWORD_RESET_CODE_MAX_ATTEMPTS: int = 5
    PASSWORD_RESET_REQUEST_COOLDOWN_SECONDS: int = 60
    PASSWORD_RESET_REQUEST_MAX_PER_IP: int = 5
    PASSWORD_RESET_REQUEST_WINDOW_MINUTES: int = 60
    PASSWORD_RESET_CONFIRM_MAX_PER_IP: int = 20
    PASSWORD_RESET_CONFIRM_WINDOW_MINUTES: int = 60

    LOGIN_MAX_ATTEMPTS_PER_EMAIL: int = 5
    LOGIN_MAX_ATTEMPTS_PER_IP: int = 20
    LOGIN_ATTEMPTS_WINDOW_MINUTES: int = 15

    APP_BASE_URL: str = "https://stankogram.ru"

    UVICORN_HOST: str = "0.0.0.0"
    UVICORN_PORT: int = 8000

    JWT_SECRET_KEY: str = Field(min_length=32)
    JWT_ENCRYPTION_ALGORITHM: str = "HS256"
    JWT_ACCESS_EXP_MINUTES: int = 5
    JWT_REFRESH_EXP_DAYS: int = 14

    REFRESH_TOKEN_COOKIE_PATH: str = "/api"

    PRESENCE_TTL_SECONDS: int = 60
    PRESENCE_HEARTBEAT_SECONDS: int = 20

    SMTP_LOGIN: str = Field(min_length=1)
    SMTP_PASSWORD: str = Field(min_length=1)
    SMTP_SERVER: str = "smtp.yandex.ru"
    SMTP_PORT: int = 587

    ENCRYPTION_KEY: str = Field(min_length=44)

    S3_ENDPOINT_URL: str = "https://s3.ru-7.storage.selcloud.ru"
    S3_REGION: str = "ru-7"
    S3_BUCKET: str = "stankogram-s3"
    S3_ADDRESSING_STYLE: Literal["virtual", "path"] = "virtual"
    S3_ACCESS_KEY_ID: str = Field(min_length=1)
    S3_SECRET_ACCESS_KEY: str = Field(min_length=1)
    S3_UPLOAD_URL_EXP_SECONDS: int = 600
    S3_DOWNLOAD_URL_EXP_SECONDS: int = 3600

    ATTACHMENTS_MAX_PER_MESSAGE: int = 10
    ATTACHMENT_MAX_IMAGE_SIZE: int = 20 * 1024 * 1024
    ATTACHMENT_MAX_VIDEO_SIZE: int = 100 * 1024 * 1024
    ATTACHMENT_MAX_FILE_SIZE: int = 50 * 1024 * 1024
    ATTACHMENT_THUMBNAIL_MAX_SIZE: int = 1024 * 1024

    AVATAR_MAX_SIZE: int = 2 * 1024 * 1024

    SCHEDULE_MAX_FILES: int = Field(default=50, ge=1)
    SCHEDULE_MAX_FILE_SIZE: int = Field(default=5 * 1024 * 1024, ge=1)

    USERS_IMPORT_MAX_ROWS: int = 100
    USERS_IMPORT_MAX_SCAN_ROWS: int = 10000
    USERS_IMPORT_MAX_FILE_SIZE: int = 5 * 1024 * 1024
    USERS_IMPORT_MAX_VALUE_LEN: int = 100

    @property
    def DATABASE_URL(self) -> str:
        return (
            f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}"
            f"@database:5432/{self.POSTGRES_DB}"
        )

    @property
    def REDIS_URL(self) -> str:
        return "redis://redis:6379/0"


settings = Settings()
