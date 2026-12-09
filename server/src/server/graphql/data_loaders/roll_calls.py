from strawberry.dataloader import DataLoader

from ...services.roll_calls import RollCallService
from ..types.roll_calls import RollCall

type ROLL_CALL_BY_MESSAGE_ID_LOADER = DataLoader[int, RollCall | None]


def build_roll_call_by_message_id_loader(
    roll_call_service: RollCallService,
) -> ROLL_CALL_BY_MESSAGE_ID_LOADER:
    async def load_fn(keys: list[int]) -> list[RollCall | None]:
        message_id_to_roll_call = {
            instance.message_id: RollCall.from_schema(instance)
            for instance in await roll_call_service.get_list(message_ids=keys)
        }

        return [message_id_to_roll_call.get(key) for key in keys]

    return DataLoader(load_fn=load_fn)
