from datetime import datetime
from typing import Literal, Self

import jwt
from pydantic import AliasChoices, AliasPath, Field

from ...config import settings
from ...enums.users import UserRole
from ..base import BaseResponse, Schema, XlsxFileSchema


class JWTsSchema(Schema):
    access_token: str
    refresh_token: str


class JWTPayload(Schema):
    id: int
    is_admin: bool
    jti: str
    type: Literal["refresh", "access"]
    exp: datetime

    def generate_token(self) -> str:
        return jwt.encode(
            payload=self.model_dump(),
            key=settings.JWT_SECRET_KEY,
            algorithm=settings.JWT_ENCRYPTION_ALGORITHM,
        )

    @classmethod
    def from_token(cls, token: str) -> Self:
        return cls.model_validate(
            jwt.decode(
                jwt=token,
                key=settings.JWT_SECRET_KEY,
                algorithms=[settings.JWT_ENCRYPTION_ALGORITHM],
            )
        )


class UserResponse(BaseResponse):
    name: str
    surname: str
    patronymic: str | None
    email: str
    hashed_password: str
    role: UserRole
    is_admin: bool
    is_blocked: bool
    full_name: str
    last_online_at: datetime | None
    university_group_id: int | None = Field(
        default=None,
        validation_alias=AliasChoices(
            "university_group_id", AliasPath("student", "university_group_id")
        ),
    )


class UserImportRowSchema(Schema):
    name: str
    surname: str
    patronymic: str | None
    email: str
    role: str
    university_group: str | None


class UserImportResultSchema(Schema):
    row: UserImportRowSchema
    is_success: bool
    reason: str | None
    password: str | None = None
    user: UserResponse | None = None


class CreatedUserSchema(Schema):
    user: UserResponse
    password: str


class UsersImportReportSchema(Schema):
    users: list[UserResponse]
    file: XlsxFileSchema
    total: int
    succeeded: int
    failed: int
