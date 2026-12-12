from typing import Optional

from fastapi import Depends
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.group_member import GroupMember
from app.models.user import User
from app.models.group import Group


def _like_pattern(value: str) -> str:
    escaped = (
        value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    )
    return f"%{escaped}%"

class GroupMemberRepository:
    def __init__(self, db: AsyncSession = Depends(get_db)):
        self.db = db

    async def add_member(self, group_id: int, member_id: int) -> GroupMember:
        group_member = GroupMember(
            group_id = group_id,
            user_id = member_id
        )
        self.db.add(group_member)
        await self.db.flush()
        return group_member

    async def get_relation(self, group_id: int, member_id: int) -> GroupMember | None:
        query = select(GroupMember).where(
                    GroupMember.group_id == group_id,
                    GroupMember.user_id == member_id)
        result = await self.db.execute(query)
        return result.scalar_one_or_none()

    
    async def get_members(
        self,
        group_id: int,
        page: int,
        per_page: int,
        sort_by: str,
        sort_order: str,
        search: str | None = None,
    ) -> tuple[list[User], int]:
        query = (
            select(User)
            .join(GroupMember)
            .where(GroupMember.group_id == group_id)
        )
        query_count = (
            select(func.count(User.id))
            .join(GroupMember)
            .where(GroupMember.group_id == group_id)
        )
        
        if search:
            pattern = _like_pattern(search)
            condition = User.username.ilike(pattern, escape="\\")
            if search.isdigit():
                condition = or_(condition, User.id == int(search))
            query = query.where(condition)
            query_count = query_count.where(condition)

        sort_columns = {
            "id": User.id,
            "username": User.username,
        }
        column = sort_columns[sort_by]
        query = query.order_by(
            column.desc() if sort_order == "desc" else column.asc()
        )
        query = query.offset((page - 1) * per_page).limit(per_page)
        result = await self.db.execute(query)
        total = await self.db.execute(query_count)
        return list(result.scalars().all()), total.scalar_one()

    async def get_all_members(self, group_id: int) -> list[User]:
        query = (
            select(User)
            .join(GroupMember)
            .where(GroupMember.group_id == group_id)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all())


    async def remove_member(self, member_id: int, group_id: int) -> bool:
        member = await self.get_relation(member_id=member_id, group_id=group_id)
        if member is None:
            return False
        await self.db.delete(member)
        return True