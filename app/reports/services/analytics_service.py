from datetime import date, datetime, time

from fastapi import Depends

from app.core.cache import cache
from app.exceptions.custom_exceptions import BadRequestError
from app.repositories.analytics_repo import AnalyticsRepository
from app.schemas.transaction import TransactionType


class AnalyticsService:
    def __init__(self, repo: AnalyticsRepository = Depends()):
        self.repo = repo

    @cache(ttl=60)
    async def sales_by_category(
        self, user_id: int, *, date_from: date, date_to: date, type: TransactionType
    ):
        if date_from > date_to:
            raise BadRequestError("Начало периода позже его окончания", "date_from")

        rows = await self.repo.category_report(
            user_id, datetime.combine(date_from, time.min),
            datetime.combine(date_to, time.max), type,
        )
        return [
            {
                "category": row.category,
                "count": row.count,
                "total": float(row.total),
                "average": float(row.average),
            }
            for row in rows
        ]
