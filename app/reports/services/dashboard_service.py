from datetime import datetime, timedelta

from fastapi import Depends

from app.reports.schemas import DashboardSummary, Period
from app.services.analytics_service import AnalyticsService


def period_dates(period: Period):
    days = {"day": 1, "week": 7, "month": 30, "year": 365}
    end = datetime.utcnow()
    start = end.replace(hour=0, minute=0, second=0, microsecond=0)
    return start - timedelta(days=days[period] - 1), end


class DashboardService:
    def __init__(self, analytics: AnalyticsService = Depends()):
        self.analytics = analytics

    async def get_kpi_summary(self, user_id: int, period: Period):
        start, end = period_dates(period)
        rows = await self.analytics.repo.total_by_type(user_id, start, end)
        totals = {row.type: row.total for row in rows}
        income = totals.get("income", 0)
        expense = totals.get("expense", 0)
        expenses = sum(row.count for row in rows if row.type == "expense")
        return DashboardSummary(
            period=period,
            income=income,
            expense=expense,
            balance=round(income - expense, 2),
            count=sum(row.count for row in rows),
            avg_expense=round(expense / expenses, 2) if expenses else 0,
        )

    async def get_sales_chart_data(self, user_id: int, period: Period):
        start, end = period_dates(period)
        granularity = "month" if period == "year" else "day"
        return await self.analytics.timeline(user_id, start, end, granularity)

    async def get_top_products(self, user_id: int, period: Period, limit: int):
        start, end = period_dates(period)
        return await self.analytics.top_categories(user_id, start, end, "expense", limit)
