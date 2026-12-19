from typing import Literal

from pydantic import BaseModel

Period = Literal["day", "week", "month", "year"]


class DashboardSummary(BaseModel):
    period: Period
    income: float
    expense: float
    balance: float
    count: int
    avg_expense: float


class CategoryRow(BaseModel):
    category: str
    count: int
    total: float
    average: float
