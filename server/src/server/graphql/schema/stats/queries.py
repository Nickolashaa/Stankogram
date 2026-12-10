import strawberry

from ...context import AuthorizedAppInfo
from ...permissions.auth import IsAdmin, IsAuthenticated
from ...types.stats import AdminStats

MIN_DAYS = 1
MAX_DAYS = 90


@strawberry.type
class StatsQuery:
    @strawberry.field(permission_classes=[IsAuthenticated, IsAdmin])
    async def admin_stats(
        self,
        info: AuthorizedAppInfo,
        timezone: str = "UTC",
        days: int = 14,
    ) -> AdminStats:
        services = info.context.services

        resolved_timezone = await services.stats_service.resolve_timezone(timezone)
        stats = await services.stats_service.get(
            timezone=resolved_timezone,
            days=min(max(days, MIN_DAYS), MAX_DAYS),
        )

        user_ids = await services.stats_service.active_user_ids()
        online = sum(await services.presence_service.are_online(user_ids))

        return AdminStats.from_schema(stats, online)
