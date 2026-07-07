from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.announcement import Announcement
from app.repositories.base import BaseRepository


class AnnouncementRepository(BaseRepository):
    Model = Announcement

    async def get_by_neighborhood(
        self, neighborhood_id: uuid.UUID, skip: int = 0, limit: int = 20
    ) -> tuple[list[Announcement], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Announcement)
            .where(Announcement.neighborhood_id == neighborhood_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Announcement)
            .where(Announcement.neighborhood_id == neighborhood_id)
            .order_by(desc(Announcement.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total
