import strawberry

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
            instance = await info.context.services.university_group_service.update(
                id=id, title=title
            )
            await info.context.session.commit()
            return UniversityGroup.from_schema(instance)
        except ObjectNotFound as e:
            await info.context.session.rollback()
            return ObjectNotFoundError.from_service_exception(e)
        except ObjectAlreadyExists as e:
            await info.context.session.rollback()
            return ObjectAlreadyExistsError.from_service_exception(e)
