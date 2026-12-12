from fastapi import Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.group import Group
from app.repositories.grouprepo import GroupRepository
from app.repositories.group_members_repo import GroupMemberRepository
from app.schemas.group import GroupResponseMetaData
from app.exceptions.custom_exceptions import NotFoundError, BadRequestError
from app.database import get_db


class GroupService:
    allowed_sort_fields = ["id", "name", "owner_id"]

    def __init__(self, group_repo: GroupRepository = Depends(), group_member_repo: GroupMemberRepository = Depends(), db: AsyncSession = Depends(get_db)):
        self.group_repo = group_repo
        self.group_member_repo = group_member_repo
        self.db = db

    async def create_group(self, name: str, user_id: int) -> Group:
        try:
            group = await self.group_repo.create(name, user_id)
            await self.group_member_repo.add_member(group_id=group.id, member_id=user_id)
            await self.db.commit()
            return group
        except Exception as e:
            await self.db.rollback()
            raise


    async def get_groups(
        self, 
        user_id: int,
        page: int,
        per_page: int,
        sort_by: str,
        sort_order: str,
        search: str | None = None,
    ) -> GroupResponseMetaData:
        
        if sort_by not in self.allowed_sort_fields:
            raise BadRequestError(f"Invalid sort field {sort_by}", "sort_by")
        
        groups, total = await self.group_repo.get_all(
            user_id,
            page=page,
            per_page=per_page,
            sort_by=sort_by,
            sort_order=sort_order,
            search=search,
        )
        return{
        "items":
        [
            {
                "id": g.id,
                "name": g.name,
                "owner_id": g.owner_id
            }
            for g in groups
        ],
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": (total + per_page - 1) // per_page
        }

    async def get_group(self, group_id: int, user_id: int) -> Group:
        group = await self.group_repo.get_by_id(group_id, user_id)
        if group is None:
            raise NotFoundError("Group", group_id)
        return group

    async def replace_group(
        self, data: dict, group_id: int, user_id: int
    ) -> Group:
        try:
            updated = await self.group_repo.update(data, group_id, user_id)
            if updated is None:
                raise NotFoundError("Group", group_id)
            await self.db.commit()
            return updated
        except Exception as e:
            await self.db.rollback()
            raise

    async def update_group(
        self, data: dict, group_id: int, user_id: int
    ) -> Group:
        try:
            updated = await self.group_repo.update(data, group_id, user_id)
            if updated is None:
                raise NotFoundError("Group", group_id)
            await self.db.commit()
            return updated
        except Exception as e:
            await self.db.rollback()
            raise

    async def delete_group(self, group_id: int, user_id: int) -> None:
        try:
            deleted = await self.group_repo.delete(group_id, user_id)
            if not deleted:
                raise NotFoundError("Group", group_id)
            await self.db.commit()
        except Exception as e:
            await self.db.rollback()
            raise
        