import strawberry

from ...context import AuthorizedAppInfo
from ...permissions.auth import IsAdmin, IsAuthenticated
from ...types.universities import UniversityGroup


@strawberry.type
class UniversityGroupQuery:
    @strawberry.field(permission_classes=[IsAuthenticated, IsAdmin])
    async def university_groups(
        self,
        info: AuthorizedAppInfo,
    ) -> list[UniversityGroup]:
        groups = await info.context.services.university_group_service.get_list()

        return [UniversityGroup.from_schema(instance) for instance in groups]
