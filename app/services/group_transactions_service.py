from typing import Optional
from datetime import datetime

from fastapi import Depends

from app.models.group import Group
from app.repositories.group_transactions_repo import GroupTransactionRepository
from app.services.group_members_service import GroupMembersService
from app.services.transaction_service import TransactionService
from app.exceptions.custom_exceptions import NotFoundError, BadRequestError
from app.schemas.transaction import TransactionResponseMetaData
from app.schemas.input_data import TransactionFilters, TransactionSortParams


class GroupTransactionService:
    allowed_sort_fields = ["id", "title", "category", "amount", "created_at"]

    def __init__(self, group_transaction_repo: GroupTransactionRepository = Depends(), group_member_service: GroupMembersService = Depends(), transaction_service: TransactionService = Depends()):
        self.group_member_service=group_member_service
        self.group_transaction_repo=group_transaction_repo
        self.transaction_service=transaction_service

    async def add_transaction_in_group(self, group_id: int, transaction_id: int, user_id:int):
        await self.group_member_service.check_relation_exists(group_id=group_id, user_id=user_id)
        relation = await self.group_transaction_repo.get_relation(group_id=group_id, transaction_id=transaction_id)
        if relation:
            raise BadRequestError("Transaction already in group")
        transaction = await self.transaction_service.get_transaction(transaction_id, user_id)
        if not transaction:
            raise BadRequestError("Transaction not exist")
        result = await self.group_transaction_repo.add_transaction(group_id=group_id,transaction_id=transaction_id)
        return result

    
    async def get_group_transactions(
            self,
            group_id: int,
            user_id:int,
            sort_params: TransactionSortParams,
            filters: TransactionFilters
    ) -> TransactionResponseMetaData:
        await self.group_member_service.check_relation_exists(group_id=group_id, user_id=user_id)
        if sort_params.sort_by not in self.allowed_sort_fields:
            raise BadRequestError(f"invalid sort field {sort_params.sort_by}", "sort_by")
        if filters.min_amount is not None and filters.max_amount is not None and filters.min_amount > filters.max_amount:
            raise BadRequestError("min_amount must be less than or equal to max_amount", "min_amount")
        transactions, total = await self.group_transaction_repo.get_transactions(
            group_id=group_id,
            filters=filters,
            sort_params=sort_params
            )
        return {
        "items":
        [
            {
                "id": t.id,
                "title": t.title,
                "type": t.type,
                "category": t.category,
                "amount": t.amount,
                "created_at": t.created_at,
            }
            for t in transactions
        ],
        "total": total,
        "page": sort_params.page,
        "per_page": sort_params.per_page,
        "total_pages": (total + sort_params.per_page - 1) // sort_params.per_page
        }

    async def remove_transaction_from_group(self, transaction_id: int, group_id: int, user_id:int):
        await self.group_member_service.check_relation_exists(group_id=group_id, user_id=user_id)
        removed = await self.group_transaction_repo.remove_transaction(transaction_id=transaction_id, group_id=group_id)
        if not removed:
            raise NotFoundError("Group", group_id)