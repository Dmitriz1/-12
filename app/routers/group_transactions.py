from typing import Optional
from datetime import datetime

from fastapi import APIRouter, Depends, status, Query

from app.routers.auth import auth_required
from app.schemas.transaction import TransactionResponseMetaData
from app.schemas.input_data import TransactionSortParams, TransactionFilters
from app.services.group_transactions_service import GroupTransactionService

router = APIRouter(prefix="/groups/{group_id}/transactions", tags=["group_transactions"])

@router.post(
    "/{transaction_id}",
    status_code=status.HTTP_201_CREATED,
    summary="Добавить транзакцию в группу",
)
async def create(
    group_id: int,
    transaction_id: int,
    service: GroupTransactionService = Depends(),
    user_id: int = Depends(auth_required),
):
    await service.add_transaction_in_group(group_id=group_id, transaction_id=transaction_id, user_id=user_id)

@router.get(
    "/",
    response_model=TransactionResponseMetaData,
    summary="Список транзакций группы",
)
async def get_all(
    group_id: int,
    service: GroupTransactionService = Depends(),
    user_id: int = Depends(auth_required),
    sort_params: TransactionSortParams = Query(),
    filters: TransactionFilters = Query()
):
    return await service.get_group_transactions(
        group_id=group_id,
        user_id=user_id,
        sort_params=sort_params,
        filters=filters
    )

@router.delete(
    "/{transaction_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить транзакцию из группы",
)
async def delete(
    transaction_id: int,
    group_id: int,
    service: GroupTransactionService = Depends(),
    user_id: int = Depends(auth_required),
):
    await service.remove_transaction_from_group(transaction_id=transaction_id, group_id=group_id, user_id=user_id)