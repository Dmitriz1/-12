from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class TransactionSortParams(BaseModel):
    page: int = Field(1, ge=1)
    per_page: int = Field(25, ge=1, le=100)
    sort_by: str = Field("created_at", description="Поле сортировки")
    sort_order: str = Field("desc", pattern="^(asc|desc)$")

class TransactionFilters(BaseModel):    
    category: Optional[str] = None
    dt_from: Optional[datetime] = None
    dt_to: Optional[datetime] = None
    type: Optional[str] = Field(None, pattern="^(income|expense)$")
    search: Optional[str] = Field(None, min_length=2)
    min_amount: Optional[float] = Field(None, ge=0)
    max_amount: Optional[float] = Field(None, ge=0)