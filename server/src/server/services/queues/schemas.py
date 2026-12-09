from ..base import BaseResponse


class QueueMemberResponse(BaseResponse):
    queue_id: int
    user_id: int
    position: int


class QueueResponse(BaseResponse):
    university_group_id: int
    title: str
    members: list[QueueMemberResponse]
