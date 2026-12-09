from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..services.roll_calls import RollCallService
from .session import get_session


async def get_roll_call_service(
    session: AsyncSession = Depends(get_session),
) -> RollCallService:
    return RollCallService(session)
