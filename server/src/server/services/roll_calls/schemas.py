from datetime import datetime

from ..base import BaseResponse


class RollCallMarkResponse(BaseResponse):
    roll_call_id: int
    user_id: int


class RollCallResponse(BaseResponse):
    message_id: int
    chat_id: int
    deadline: datetime
    marks: list[RollCallMarkResponse]
