import strawberry

from ....services.auth.types import (
    UserCreateParams,
    UserCredentials,
    UserGetListFilters,
    UserUpdateParams,
)
from .enums import EUserRole


@strawberry.input
class UserIn:
    name: str
    surname: str
    patronymic: str | None
    email: str
    role: EUserRole
    is_admin: bool
    university_group_id: strawberry.Maybe[int | None]

    def to_create_service_params(self) -> UserCreateParams:
        return UserCreateParams(
            name=self.name,
            surname=self.surname,
            patronymic=self.patronymic,
            email=self.email,
            role=self.role,
            is_admin=self.is_admin,
            university_group_id=self.university_group_id.value
            if self.university_group_id
            else None,
        )

    def to_update_service_params(self) -> UserUpdateParams:
        params = UserUpdateParams(
            name=self.name,
            surname=self.surname,
            patronymic=self.patronymic,
            email=self.email,
            role=self.role,
            is_admin=self.is_admin,
        )
        if self.university_group_id is not None:
            params["university_group_id"] = self.university_group_id.value
        return params


@strawberry.input
class UserCredentialsIn:
    email: str
    password: str

    def to_service_params(
        self,
    ) -> UserCredentials:
        return UserCredentials(
            email=self.email,
            password=self.password,
        )


@strawberry.input
class UserFiltersIn:
    search_query: strawberry.Maybe[str]
    role: strawberry.Maybe[EUserRole]
    is_admin: strawberry.Maybe[bool]
    is_blocked: strawberry.Maybe[bool]
    university_group_id: strawberry.Maybe[int | None]

    def to_service_params(
        self,
    ) -> UserGetListFilters:
        filters: UserGetListFilters = {}
        if self.search_query is not None:
            filters["search_query"] = self.search_query.value
        if self.role is not None:
            filters["role"] = self.role.value
        if self.is_admin is not None:
            filters["is_admin"] = self.is_admin.value
        if self.is_blocked is not None:
            filters["is_blocked"] = self.is_blocked.value
        if self.university_group_id is not None:
            filters["university_group_id"] = self.university_group_id.value
        return filters
