from datetime import datetime
from typing import Optional

from fastapi import Depends
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.transaction import Transaction
from app.schemas.input_data import TransactionFilters, TransactionSortParams 


class TransactionRepository:
    def __init__(self, db: AsyncSession = Depends(get_db)):
        self.db = db

    async def create(self, data: dict, user_id: int) -> Transaction:
        transaction = Transaction(**data, user_id=user_id)
        self.db.add(transaction)
        await self.db.commit()
        await self.db.refresh(transaction)
        return transaction

    async def get_by_id(
        self, tx_id: int, user_id: int
    ) -> Optional[Transaction]:
        result = await self.db.execute(
            select(Transaction).where(
                Transaction.id == tx_id,
                Transaction.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    def _filters(
        self,
        filters = TransactionFilters
    ) -> list:
        filterslist = []
        if filters.type:
            filterslist.append(Transaction.type == filters.type)
        if filters.category:
            filterslist.append(Transaction.category == filters.category)
        if filters.dt_from:
            filterslist.append(Transaction.created_at >= filters.dt_from)
        if filters.dt_to:
            filterslist.append(Transaction.created_at <= filters.dt_to)
        if filters.min_amount is not None:
            filterslist.append(Transaction.amount >= filters.min_amount)
        if filters.max_amount is not None:
            filterslist.append(Transaction.amount <= filters.max_amount)
        if filters.search:
            escaped = (
                filters.search.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
            )
            pattern = f"%{escaped}%"
            filterslist.append(
                or_(
                    Transaction.title.ilike(pattern, escape="\\"),
                    Transaction.category.ilike(pattern, escape="\\"),
                )
            )
        return filterslist

    async def get_all_transactions(
        self,
        user_id: int,
        sort_params: TransactionSortParams,
        filters: TransactionFilters
    ) -> tuple[list[Transaction], int]:
        filterslist = [
            Transaction.user_id == user_id,
            *self._filters(
            filters=filters
        )]

        sort_colums = {
            "id": Transaction.id,
            "title": Transaction.title,
            "category": Transaction.category,
            "amount": Transaction.amount,
            "created_at": Transaction.created_at
        }
        column = sort_colums[sort_params.sort_by]

        total = await self.db.execute(
            select(func.count(Transaction.id)).where(*filterslist)
        )
        query = (
            select(Transaction)
            .where(*filterslist)
            .order_by(column.desc() if sort_params.sort_order == "desc" else column.asc())
            .offset((sort_params.page - 1) * sort_params.per_page)
            .limit(sort_params.per_page)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all()), total.scalar_one()

    async def get_for_export(
        self,
        user_id: int,
        category: Optional[str] = None,
        dt_from: Optional[datetime] = None,
        dt_to: Optional[datetime] = None,
    ) -> list[Transaction]:
        filters = TransactionFilters(category=category, dt_from=dt_from, dt_to=dt_to)
        result = await self.db.execute(
            select(Transaction)
            .where(Transaction.user_id == user_id, *self._filters(filters))
            .order_by(Transaction.created_at.desc())
        )
        return list(result.scalars().all())

    async def update(
        self, data: dict, tx_id: int, user_id: int
    ) -> Optional[Transaction]:
        transaction = await self.get_by_id(tx_id, user_id)
        if transaction is None:
            return None
        for key, value in data.items():
            setattr(transaction, key, value)
        await self.db.commit()
        await self.db.refresh(transaction)
        return transaction

    async def delete(self, tx_id: int, user_id: int) -> bool:
        transaction = await self.get_by_id(tx_id, user_id)
        if transaction is None:
            return False
        await self.db.delete(transaction)
        await self.db.commit()
        return True
