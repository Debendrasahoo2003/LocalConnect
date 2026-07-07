from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.follower import Follower
from app.models.user import User
from app.repositories.base import BaseRepository


class FollowerRepository(BaseRepository):
    Model = Follower

    async def follow(
        self, follower_id: uuid.UUID, following_id: uuid.UUID
    ) -> Follower:
        follow = Follower(
            follower_id=follower_id,
            following_id=following_id,
        )
        self.db.add(follow)
        await self.db.flush()
        await self.db.refresh(follow)
        return follow

    async def unfollow(
        self, follower_id: uuid.UUID, following_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(Follower).where(
                Follower.follower_id == follower_id,
                Follower.following_id == following_id,
            )
        )
        follow = result.scalar_one_or_none()
        if not follow:
            return False
        await self.db.delete(follow)
        await self.db.flush()
        return True

    async def is_following(
        self, follower_id: uuid.UUID, following_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(
                select(Follower)
                .where(
                    Follower.follower_id == follower_id,
                    Follower.following_id == following_id,
                )
                .exists()
            )
        )
        return result.scalar_one()

    async def get_followers(
        self, user_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Follower], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Follower)
            .where(Follower.following_id == user_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Follower)
            .where(Follower.following_id == user_id)
            .order_by(desc(Follower.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_following(
        self, user_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Follower], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Follower)
            .where(Follower.follower_id == user_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Follower)
            .where(Follower.follower_id == user_id)
            .order_by(desc(Follower.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_follower_count(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(Follower)
            .where(Follower.following_id == user_id)
        )
        return result.scalar_one()

    async def get_following_count(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(Follower)
            .where(Follower.follower_id == user_id)
        )
        return result.scalar_one()

    async def get_mutual_follows(
        self, user1_id: uuid.UUID, user2_id: uuid.UUID
    ) -> list[User]:
        user1_following = (
            select(Follower.following_id)
            .where(Follower.follower_id == user1_id)
        )
        user2_following = (
            select(Follower.following_id)
            .where(Follower.follower_id == user2_id)
        )

        result = await self.db.execute(
            select(User).where(
                User.id.in_(user1_following),
                User.id.in_(user2_following),
            )
        )
        return list(result.scalars().all())
