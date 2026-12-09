from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from ..services.universities import UniversityGroupService
from .session import get_session


async def get_university_group_service(
    session: AsyncSession = Depends(get_session),
) -> UniversityGroupService:
    return UniversityGroupService(session)
