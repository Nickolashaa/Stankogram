from strawberry.dataloader import DataLoader

from ...services.universities import UniversityGroupService
from ..types.universities import UniversityGroup

type UNIVERSITY_GROUP_LOADER = DataLoader[int, UniversityGroup]


def build_university_groups_loader(
    university_group_service: UniversityGroupService,
) -> UNIVERSITY_GROUP_LOADER:
    async def load_fn(keys: list[int]) -> list[UniversityGroup]:
        group_id_to_group = {
            group.id: group
            for group in await university_group_service.get_list(ids=keys)
        }

        return [UniversityGroup.from_schema(group_id_to_group[key]) for key in keys]

    return DataLoader(load_fn=load_fn)
