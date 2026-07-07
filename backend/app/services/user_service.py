from __future__ import annotations

import math
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func, or_, and_, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
)
from app.models.enums import ActivityType, NotificationType
from app.models.follower import Follower
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.repositories.follower_repository import FollowerRepository
from app.repositories.activity_log_repository import ActivityLogRepository
from app.schemas.common import PaginatedResponse
from app.schemas.user import UpdateProfileRequest, UserPublic
from app.services.base import BaseService
from app.services.notification_service import NotificationService
from app.services.upload_service import UploadService


class UserService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.user_repo = self._get_repo(UserRepository)
        self.follower_repo = self._get_repo(FollowerRepository)
        self.activity_repo = self._get_repo(ActivityLogRepository)
        self.notification_service = NotificationService(db)
        self.upload_service = UploadService(db)

    async def get_profile(self, user_id: UUID) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        return user

    async def get_public_profile(self, user_id: UUID) -> UserPublic:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        return UserPublic.model_validate(user)

    async def update_profile(self, user_id: UUID, data: UpdateProfileRequest) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(user, key):
                setattr(user, key, value)

        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def upload_profile_picture(self, user_id: UUID, file: Any) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        url = await self.upload_service.upload_avatar(user_id, file)
        user.profile_picture_url = url
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def upload_cover_image(self, user_id: UUID, file: Any) -> User:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        url = await self.upload_service.upload_cover(user_id, file)
        user.cover_image_url = url
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def search_users(
        self, query: str, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(User)
            .where(
                or_(
                    User.username.ilike(f"%{query}%"),
                    User.full_name.ilike(f"%{query}%"),
                )
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(User.id)).where(
            or_(
                User.username.ilike(f"%{query}%"),
                User.full_name.ilike(f"%{query}%"),
            )
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[UserPublic.model_validate(u) for u in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_followers(
        self, user_id: UUID, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(Follower)
            .where(Follower.following_id == user_id)
            .options(joinedload(Follower.follower))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Follower.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Follower.id)).where(
            Follower.following_id == user_id
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[UserPublic.model_validate(f.follower) for f in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_following(
        self, user_id: UUID, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(Follower)
            .where(Follower.follower_id == user_id)
            .options(joinedload(Follower.following))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Follower.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Follower.id)).where(
            Follower.follower_id == user_id
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[UserPublic.model_validate(f.following) for f in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def follow_user(self, follower_id: UUID, following_id: UUID) -> Follower:
        if follower_id == following_id:
            raise BadRequestException("Cannot follow yourself")

        following_user = await self.user_repo.get_by_id(following_id)
        if not following_user:
            raise NotFoundException("User to follow not found")

        existing = await self.follower_repo.get_by_follower_and_following(
            follower_id, following_id
        )
        if existing:
            raise ConflictException("Already following this user")

        follower = await self.follower_repo.create(
            follower_id=follower_id, following_id=following_id
        )
        await self.commit_and_refresh(follower)

        await self.notification_service.notify_new_follower(
            user_id=following_id, follower_id=follower_id
        )

        return follower

    async def unfollow_user(self, follower_id: UUID, following_id: UUID) -> None:
        existing = await self.follower_repo.get_by_follower_and_following(
            follower_id, following_id
        )
        if not existing:
            raise NotFoundException("Not following this user")

        await self.db.delete(existing)
        await self.db.commit()

    async def get_nearby_users(
        self, user_id: UUID, radius_km: float, page: int, page_size: int
    ) -> PaginatedResponse:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        if user.latitude is None or user.longitude is None:
            return PaginatedResponse(
                items=[],
                total=0,
                page=page,
                page_size=page_size,
                total_pages=0,
            )

        lat_diff = radius_km / 111.0
        lng_diff = radius_km / (111.0 * abs(math.cos(math.radians(user.latitude))) + 0.001)

        stmt = (
            select(User)
            .where(
                and_(
                    User.id != user_id,
                    User.latitude.isnot(None),
                    User.longitude.isnot(None),
                    User.latitude >= user.latitude - lat_diff,
                    User.latitude <= user.latitude + lat_diff,
                    User.longitude >= user.longitude - lng_diff,
                    User.longitude <= user.longitude + lng_diff,
                )
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(User.id)).where(
            and_(
                User.id != user_id,
                User.latitude.isnot(None),
                User.longitude.isnot(None),
                User.latitude >= user.latitude - lat_diff,
                User.latitude <= user.latitude + lat_diff,
                User.longitude >= user.longitude - lng_diff,
                User.longitude <= user.longitude + lng_diff,
            )
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[UserPublic.model_validate(u) for u in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_suggested_users(self, user_id: UUID, limit: int) -> list[UserPublic]:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        subquery = (
            select(Follower.following_id)
            .where(Follower.follower_id == user_id)
        )
        stmt = (
            select(User)
            .where(
                and_(
                    User.id != user_id,
                    User.id.notin_(subquery),
                    User.is_active.is_(True),
                )
            )
            .order_by(func.random())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        users = result.scalars().all()

        return [UserPublic.model_validate(u) for u in users]

    async def update_preferences(self, user_id: UUID, preferences: dict) -> None:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        if "notification_preferences" in preferences:
            user.notification_preferences = preferences["notification_preferences"]
        if "privacy_settings" in preferences:
            user.privacy_settings = preferences["privacy_settings"]

        await self.db.commit()

    async def get_activity(
        self, user_id: UUID, page: int, page_size: int
    ) -> PaginatedResponse:
        return await self.activity_repo.get_user_activity_paginated(
            user_id, page, page_size
        )

    async def delete_account(self, user_id: UUID) -> None:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        user.is_active = False
        user.email = f"deleted_{user.id}@localconnect.app"
        user.username = f"deleted_{user.id}"
        await self.db.commit()
