from typing import Optional

from fastapi import APIRouter, Depends, status, Query

from app.routers.auth import auth_required
from app.services.group_members_service import GroupMembersService
from app.schemas.user import UserResponseMetaData

router = APIRouter(prefix="/groups/{group_id}/members", tags=["group_members"])

@router.post(
    "/{member_id}",
    status_code=status.HTTP_201_CREATED,
    summary="Добавить участника группы",
)
async def create(
    group_id: int,
    member_id: int,
    service: GroupMembersService = Depends(),
    user_id: int = Depends(auth_required),
):
    await service.add_member_in_group(group_id=group_id, added_user_id=member_id, user_id=user_id)

@router.get(
    "/",
    response_model=UserResponseMetaData,
    summary="Список членов группы",
)
async def get_all(
    group_id: int,
    service: GroupMembersService = Depends(),
    user_id: int = Depends(auth_required),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    sort_by: str = Query("id", description="Поле сортировки: id, username"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$"),
    search: Optional[str] = Query(
        None, min_length=1, description="Поиск по имени пользователя или id"
    ),
):
    return await service.get_group_members(
        group_id=group_id,
        user_id=user_id,
        page=page,
        per_page=per_page,
        sort_by=sort_by,
        sort_order=sort_order,
        search=search
    )

@router.delete(
    "/{member_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить члена из группы",
)
async def delete(
    member_id: int,
    group_id: int,
    service: GroupMembersService = Depends(),
    user_id: int = Depends(auth_required),
):
    await service.remove_member_from_group(member_id=member_id, group_id=group_id, user_id=user_id)