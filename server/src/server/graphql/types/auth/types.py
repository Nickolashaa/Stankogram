from datetime import datetime
from typing import Self

import strawberry

from ....services.auth import AuthService
from ....services.auth.schemas import (
    CreatedUserSchema,
    JWTsSchema,
    UserResponse,
    UsersImportReportSchema,
)
from ...context import AppInfo
from ..base import IBaseMeta, IBaseType, XlsxFile
from ..universities import UniversityGroup
from .enums import EUserRole


@strawberry.type
class User(IBaseType):
    id: int
    name: str
    surname: str
    patronymic: str | None
    email: str
    role: EUserRole
    is_admin: bool
    is_blocked: bool
    full_name: str
    last_online_at: datetime | None
    university_group_id: strawberry.Private[int | None]

    @strawberry.field
    async def university_group(self, info: AppInfo) -> UniversityGroup | None:
        if self.university_group_id is None:
            return None
        return await info.context.data_loaders.university_group_loader.load(
            self.university_group_id
        )

    @strawberry.field
    def avatar_url(self, info: AppInfo) -> str:
        return info.context.services.storage_service.download_url(
            AuthService.avatar_key(self.id)
        )

    @strawberry.field
    async def is_online(self, info: AppInfo) -> bool:
        return await info.context.data_loaders.presence_loader.load(self.id)

    @classmethod
    def from_schema(
        cls,
        instance: UserResponse,
    ) -> Self:
        return cls(
            id=instance.id,
            name=instance.name,
            surname=instance.surname,
            patronymic=instance.patronymic,
            email=instance.email,
            role=instance.role,
            is_admin=instance.is_admin,
            is_blocked=instance.is_blocked,
            full_name=instance.full_name,
            created_at=instance.created_at,
            updated_at=instance.updated_at,
            last_online_at=instance.last_online_at,
            university_group_id=instance.university_group_id,
        )


@strawberry.type
class CreatedUser:
    user: User
    password: str

    @classmethod
    def from_schema(cls, instance: CreatedUserSchema) -> Self:
        return cls(
            user=User.from_schema(instance.user),
            password=instance.password,
        )


@strawberry.type
class JWTs:
    access_token: str
    refresh_token: str

    @classmethod
    def from_schema(
        cls,
        instance: JWTsSchema,
    ) -> Self:
        return cls(
            access_token=instance.access_token,
            refresh_token=instance.refresh_token,
        )


@strawberry.type
class UsersMeta(IBaseMeta):
    users: list[User]


@strawberry.type
class UsersImportReport:
    file: XlsxFile
    total: int
    succeeded: int
    failed: int

    @classmethod
    def from_schema(cls, instance: UsersImportReportSchema) -> Self:
        return cls(
            file=XlsxFile.from_schema(instance.file),
            total=instance.total,
            succeeded=instance.succeeded,
            failed=instance.failed,
        )
