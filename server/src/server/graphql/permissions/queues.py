from typing import Any

from strawberry.permission import BasePermission

from ...services.exceptions import ObjectNotFound
from ..context import AuthorizedAppInfo


async def _university_group_id(info: AuthorizedAppInfo, **kwargs: Any) -> int | None:
    if (university_group_id := kwargs.get("university_group_id")) is not None:
        return university_group_id

    try:
        queue = await info.context.services.queue_service.get(kwargs["queue_id"])
    except ObjectNotFound:
        return None

    return queue.university_group_id


class IsUniversityGroupMember(BasePermission):
    message = "User is not university group member"

    async def has_permission(
        self, source: Any, info: AuthorizedAppInfo, **kwargs: Any
    ) -> bool:
        if info.context.current_user.is_admin:
            return True

        university_group_id = await _university_group_id(info, **kwargs)

        return (
            university_group_id is not None
            and info.context.current_user.university_group_id == university_group_id
        )


class IsUniversityGroupAdmin(BasePermission):
    message = "User is not university group admin"

    async def has_permission(
        self, source: Any, info: AuthorizedAppInfo, **kwargs: Any
    ) -> bool:
        if info.context.current_user.is_admin:
            return True

        university_group_id = await _university_group_id(info, **kwargs)
        if university_group_id is None:
            return False

        services = info.context.services
        chat = await services.chat_service.get_by_university_group_or_none(
            university_group_id
        )
        if chat is None:
            return False

        link = await services.chat_participant_service.get_or_none(
            chat_id=chat.id, user_id=info.context.current_user.id
        )

        return link is not None and link.is_admin
