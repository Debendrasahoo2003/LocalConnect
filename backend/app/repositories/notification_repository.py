from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import and_, desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification
from app.models.user import User
from app.repositories.base import BaseRepository


class NotificationRepository(BaseRepository):
    Model = Notification

    async def create_notification(self, **kwargs) -> Notification:
        notification = Notification(**kwargs)
        self.db.add(notification)
        await self.db.flush()
        await self.db.refresh(notification)
        return notification

    async def bulk_create_notifications(
        self, notifications: list[dict]
    ) -> list[Notification]:
        objs = [Notification(**item) for item in notifications]
        self.db.add_all(objs)
        await self.db.flush()
        for obj in objs:
            await self.db.refresh(obj)
        return objs

    async def get_user_notifications(
        self,
        user_id: uuid.UUID,
        skip: int,
        limit: int,
        unread_only: bool = False,
    ) -> tuple[list[Notification], int]:
        filters = [Notification.user_id == user_id]
        if unread_only:
            filters.append(Notification.is_read == False)

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Notification)
            .where(and_(*filters))
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Notification)
            .where(and_(*filters))
            .order_by(desc(Notification.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_unread_count(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(Notification)
            .where(
                Notification.user_id == user_id,
                Notification.is_read == False,
            )
        )
        return result.scalar_one()

    async def mark_as_read(
        self, notification_ids: list[uuid.UUID]
    ) -> None:
        await self.db.execute(
            update(Notification)
            .where(Notification.id.in_(notification_ids))
            .values(is_read=True, read_at=datetime.utcnow())
        )
        await self.db.flush()

    async def mark_all_as_read(self, user_id: uuid.UUID) -> None:
        await self.db.execute(
            update(Notification)
            .where(
                Notification.user_id == user_id,
                Notification.is_read == False,
            )
            .values(is_read=True, read_at=datetime.utcnow())
        )
        await self.db.flush()

    async def mark_as_seen(
        self, notification_ids: list[uuid.UUID]
    ) -> None:
        await self.db.execute(
            update(Notification)
            .where(Notification.id.in_(notification_ids))
            .values(is_seen=True)
        )
        await self.db.flush()

    async def get_notification_preferences(
        self, user_id: uuid.UUID
    ) -> dict:
        result = await self.db.execute(
            select(User.notification_preferences).where(User.id == user_id)
        )
        prefs = result.scalar_one_or_none()
        return prefs or {}

    async def update_notification_preferences(
        self, user_id: uuid.UUID, preferences: dict
    ) -> None:
        await self.db.execute(
            update(User)
            .where(User.id == user_id)
            .values(notification_preferences=preferences)
        )
        await self.db.flush()

    async def delete_notification(
        self, notification_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(Notification).where(Notification.id == notification_id)
        )
        notification = result.scalar_one_or_none()
        if not notification:
            return False
        await self.db.delete(notification)
        await self.db.flush()
        return True

    async def get_old_notifications(
        self, days: int = 30
    ) -> list[Notification]:
        cutoff = datetime.utcnow() - timedelta(days=days)
        result = await self.db.execute(
            select(Notification).where(Notification.created_at < cutoff)
        )
        return list(result.scalars().all())
