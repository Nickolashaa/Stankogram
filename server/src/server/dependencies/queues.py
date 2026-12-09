from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..services.queues import QueueService
from .session import get_session


async def get_queue_service(
    session: AsyncSession = Depends(get_session),
) -> QueueService:
    return QueueService(session)
