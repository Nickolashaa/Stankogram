from ...enums.chats import ChatType
from ..base import BaseResponse


class ChatResponse(BaseResponse):
    type: ChatType
    title: str | None
    university_group_name: str | None
