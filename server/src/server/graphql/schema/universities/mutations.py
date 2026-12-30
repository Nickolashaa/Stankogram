import strawberry

from ....enums.events import ServiceKind
from ....services.exceptions import ObjectAlreadyExists, ObjectNotFound
from ...context import AuthorizedAppInfo
from ...permissions.auth import IsAdmin, IsAuthenticated
from ...types.errors import ObjectAlreadyExistsError, ObjectNotFoundError
from ...types.universities import UniversityGroup


@strawberry.type
class UniversityGroupMutation:
    @strawberry.mutation(permission_classes=[IsAuthenticated, IsAdmin])
    async def update_university_group(
        self,
        info: AuthorizedAppInfo,
        id: int,
        title: str,
    ) -> UniversityGroup | ObjectNotFoundError | ObjectAlreadyExistsError:
        try:
            previous = await info.context.services.university_group_service.get(
                id, lock=True
            )
            instance = await info.context.services.university_group_service.update(
                id=id, title=title
            )
            history = info.context.history()
            if previous.title != instance.title:
                service = info.context.services.chat_service
                chat = await service.get_by_university_group_or_none(id)
                if chat:
                    await history.record(
                        chat.id,
                        ServiceKind.GROUP_RENAMED,
                        title=instance.title,
                        previous_title=previous.title,
                    )
            await history.commit()
            return UniversityGroup.from_schema(instance)
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)
        except ObjectAlreadyExists as e:
            await info.context.session.rollback()
            return ObjectAlreadyExistsError.from_service_exception(e)
