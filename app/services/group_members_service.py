from fastapi import Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.group_member import GroupMember
from app.models.user import User
from app.repositories.group_members_repo import GroupMemberRepository
from app.repositories.grouprepo import GroupRepository
from app.repositories.userrepo import UserRepository
from app.exceptions.custom_exceptions import NotFoundError, BadRequestError, ForbiddenError
from app.schemas.user import UserResponseMetaData


class GroupMembersService:
    allowed_sort_fields = ["id", "username"]

    def __init__(self, group_member_repo: GroupMemberRepository = Depends(), group_repo: GroupRepository = Depends(), user_repo: UserRepository = Depends(), db: AsyncSession = Depends(get_db)):
        self.group_member_repo=group_member_repo
        self.group_repo=group_repo
        self.user_repo=user_repo
        self.db=db

    async def check_relation_exists(self, user_id: int, group_id):
        relation = await self.group_member_repo.get_relation(member_id=user_id, group_id=group_id)
        if relation is None:
            raise BadRequestError("Group not exist or you not a membor", "group_id")
    
    async def add_member_in_group(self, group_id: int, added_user_id: int, user_id: int) -> GroupMember:
        try:
            await self.check_relation_exists(user_id=user_id, group_id=group_id)
            added_relation = await self.group_member_repo.get_relation(member_id=added_user_id, group_id=group_id)
            if added_relation:
                raise BadRequestError("User already in group")
            user = await self.user_repo.get_by_id(user_id=added_user_id)
            if not user:
                raise NotFoundError("User", added_user_id)
            result = await self.group_member_repo.add_member(group_id=group_id, member_id=added_user_id)
            await self.db.commit()
            return result
        except Exception as e:
            await self.db.rollback()
            raise

    async def get_group_members(
        self,
        group_id: int,
        user_id: int,
        page: int,
        per_page: int,
        sort_by: str,
        sort_order: str,
        search: str | None = None
    ) -> UserResponseMetaData:
        if sort_by not in self.allowed_sort_fields:
            raise BadRequestError(f"Invalid sort field {sort_by}", "sort_by")
        
        await self.check_relation_exists(user_id=user_id, group_id=group_id)
        users, total = await self.group_member_repo.get_members(
            group_id=group_id,
            page=page,
            per_page=per_page,
            sort_by=sort_by,
            sort_order=sort_order,
            search=search
        )
        return {
            "items": [
                {"id": u.id, "username": u.username}
                for u in users
            ],
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page,
        }

    
    async def remove_member_from_group(self, member_id: int, group_id: int, user_id: int) -> None:
        try:
            await self.check_relation_exists(user_id=user_id, group_id=group_id)
            group = await self.group_repo.get_by_id_without_user_id(group_id=group_id)
            if group.owner_id != user_id and member_id != user_id:
                raise ForbiddenError("Access denied")
            removed = await self.group_member_repo.remove_member(member_id=member_id, group_id=group_id)
            if not removed:
                raise NotFoundError("Group", group_id)
            await self.db.flush()
            other_users = await self.group_member_repo.get_all_members(group_id=group_id)
            if group.owner_id == member_id:
                print("Other users:", [(u.id, u.username) for u in other_users])
                if not other_users:
                    deleted = await self.group_repo.delete(group_id=group_id, user_id=group.owner_id)
                    print("Deleted:", deleted)
                else:
                    data = {"owner_id": other_users[0].id}
                    await self.group_repo.update(data, group_id, user_id)
            await self.db.commit()
        except Exception as e:
            await self.db.rollback()
            raise