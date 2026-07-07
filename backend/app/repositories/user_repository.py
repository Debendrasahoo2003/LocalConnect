from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import and_, desc, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import UserRole
from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository):
    Model = User

    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()

    async def get_by_username(self, username: str) -> Optional[User]:
        result = await self.db.execute(
            select(User).where(User.username == username)
        )
        return result.scalar_one_or_none()

    async def get_by_google_id(self, google_id: str) -> Optional[User]:
        result = await self.db.execute(
            select(User).where(User.google_id == google_id)
        )
        return result.scalar_one_or_none()

    async def search_users(
        self, query: str, skip: int, limit: int
    ) -> tuple[list[User], int]:
        search_filter = or_(
            User.full_name.ilike(f"%{query}%"),
            User.username.ilike(f"%{query}%"),
            User.email.ilike(f"%{query}%"),
        )
        count_result = await self.db.execute(
            select(func.count()).select_from(User).where(search_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(User)
            .where(search_filter)
            .order_by(desc(User.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_users_by_role(
        self, role: UserRole, skip: int, limit: int
    ) -> tuple[list[User], int]:
        count_result = await self.db.execute(
            select(func.count()).select_from(User).where(User.role == role)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(User)
            .where(User.role == role)
            .order_by(desc(User.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_active_users_count(self, since: datetime) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(User)
            .where(User.last_login >= since)
        )
        return result.scalar_one()

    async def get_new_users_count(self, since: datetime) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(User)
            .where(User.created_at >= since)
        )
        return result.scalar_one()

    async def update_last_login(
        self, user_id: uuid.UUID, ip_address: str
    ) -> None:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(
                last_login=func.now(),
                last_ip_address=ip_address,
            )
        )
        await self.db.flush()

    async def increment_login_attempts(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(login_attempts=User.login_attempts + 1)
            .returning(User.login_attempts)
        )
        await self.db.flush()
        return result.scalar_one()

    async def reset_login_attempts(self, user_id: uuid.UUID) -> None:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(login_attempts=0)
        )
        await self.db.flush()

    async def lock_account(
        self, user_id: uuid.UUID, until: datetime
    ) -> None:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(account_locked_until=until)
        )
        await self.db.flush()

    async def unlock_account(self, user_id: uuid.UUID) -> None:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(account_locked_until=None, login_attempts=0)
        )
        await self.db.flush()

    async def get_nearby_users(
        self,
        latitude: float,
        longitude: float,
        radius_km: float,
        skip: int,
        limit: int,
    ) -> tuple[list[User], int]:
        lat = func.radians(latitude)
        lng = func.radians(longitude)
        col_lat = func.radians(User.latitude)
        col_lng = func.radians(User.longitude)

        haversine = func.acos(
            func.sin(lat) * func.sin(col_lat)
            + func.cos(lat) * func.cos(col_lat) * func.cos(col_lng - lng)
        ) * 6371

        distance_filter = and_(
            User.latitude.isnot(None),
            User.longitude.isnot(None),
            haversine <= radius_km,
        )

        count_result = await self.db.execute(
            select(func.count()).select_from(User).where(distance_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(User)
            .where(distance_filter)
            .order_by(haversine)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_users_by_neighborhood(
        self, neighborhood_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[User], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(User)
            .where(User.neighborhood_id == neighborhood_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(User)
            .where(User.neighborhood_id == neighborhood_id)
            .order_by(desc(User.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_popular_users(
        self, skip: int, limit: int
    ) -> tuple[list[User], int]:
        count_result = await self.db.execute(
            select(func.count()).select_from(User).where(User.is_active == True)
        )
        total = count_result.scalar_one()

        from app.models.follower import Follower

        popularity = (
            select(Follower.following_id, func.count(Follower.id).label('cnt'))
            .group_by(Follower.following_id)
            .subquery()
        )

        result = await self.db.execute(
            select(User)
            .outerjoin(popularity, User.id == popularity.c.following_id)
            .where(User.is_active == True)
            .order_by(desc(popularity.c.cnt).nulls_last(), desc(User.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_online_users(
        self, skip: int, limit: int
    ) -> tuple[list[User], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(User)
            .where(User.is_online == True, User.is_active == True)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(User)
            .where(User.is_online == True, User.is_active == True)
            .order_by(desc(User.last_login))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total
