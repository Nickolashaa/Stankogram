from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..services.stats import StatsService
from .session import get_session


async def get_stats_service(
    session: AsyncSession = Depends(get_session),
) -> StatsService:
    return StatsService(session)
