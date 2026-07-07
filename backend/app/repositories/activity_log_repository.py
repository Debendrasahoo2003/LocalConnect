from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.activity_log import ActivityLog
from app.repositories.base import BaseRepository


class ActivityLogRepository(BaseRepository):
    Model = ActivityLog

    async def create_log(self, **kwargs) -> ActivityLog:
        log = ActivityLog(**kwargs)
        self.db.add(log)
        await self.db.flush()
        await self.db.refresh(log)
        return log

    async def get_user_activity(
        self, user_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[ActivityLog], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(ActivityLog)
            .where(ActivityLog.user_id == user_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(ActivityLog)
            .where(ActivityLog.user_id == user_id)
            .order_by(desc(ActivityLog.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_recent_activity(
        self, limit: int = 50
    ) -> list[ActivityLog]:
        result = await self.db.execute(
            select(ActivityLog)
            .order_by(desc(ActivityLog.created_at))
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_activity_by_type(
        self, activity_type: str, skip: int, limit: int
    ) -> tuple[list[ActivityLog], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(ActivityLog)
            .where(ActivityLog.activity_type == activity_type)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(ActivityLog)
            .where(ActivityLog.activity_type == activity_type)
            .order_by(desc(ActivityLog.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_activity_stats(
        self, since: datetime
    ) -> dict:
        result = await self.db.execute(
            select(
                ActivityLog.activity_type,
                func.count(ActivityLog.id).label('count'),
            )
            .where(ActivityLog.created_at >= since)
            .group_by(ActivityLog.activity_type)
        )
        stats = {}
        for row in result.all():
            stats[row.activity_type.value] = row.count
        return stats
