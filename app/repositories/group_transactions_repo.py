from typing import Optional
from datetime import datetime

from fastapi import Depends
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.group_transaction import GroupTransaction
from app.models.transaction import Transaction
from app.repositories.transactionrepo import TransactionRepository
from app.schemas.input_data import TransactionFilters, TransactionSortParams 


class GroupTransactionRepository:
    def __init__(self, db: AsyncSession = Depends(get_db), transactionrepo: TransactionRepository = Depends()):
        self.db = db
        self.transactionrepo = transactionrepo

    async def add_transaction(self, group_id: int, transaction_id: int) -> Transaction:
        group_transaction = GroupTransaction(
            group_id = group_id,
            transaction_id = transaction_id
        )
        self.db.add(group_transaction)
        await self.db.commit()
        await self.db.refresh(group_transaction)
        return group_transaction

    async def get_relation(self, group_id: int, transaction_id: int) -> GroupTransaction | None:
        query = select(GroupTransaction).where(
                    GroupTransaction.group_id == group_id,
                    GroupTransaction.transaction_id == transaction_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    async def get_transactions(
        self,
        group_id: int,
        sort_params: TransactionSortParams,
        filters: TransactionFilters
    ) -> tuple[list[Transaction], int]:
        filterslist = [
            GroupTransaction.group_id == group_id,
            *self.transactionrepo._filters(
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
            select(func.count(Transaction.id)).join(GroupTransaction).where(*filterslist)
        )
        query = (select(Transaction)
            .join(GroupTransaction)
            .where(*filterslist)
            .order_by(column.desc() if sort_params.sort_order == "desc" else column.asc())
            .offset((sort_params.page - 1) * sort_params.per_page)
            .limit(sort_params.per_page)
        )
        
        result = await self.db.execute(query)
        return list(result.scalars().all()), total.scalar_one()
    
    async def remove_transaction(self, transaction_id: int, group_id: int) -> bool:
        member = await self.get_relation(transaction_id=transaction_id, group_id=group_id)
        if member is None:
            return False
        await self.db.delete(member)
        await self.db.commit()
        return True