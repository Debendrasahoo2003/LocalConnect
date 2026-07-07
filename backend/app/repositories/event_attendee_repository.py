from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import AttendeeStatus
from app.models.event_attendee import EventAttendee
from app.repositories.base import BaseRepository


class EventAttendeeRepository(BaseRepository):
    Model = EventAttendee

    async def get_by_event_and_user(
        self, event_id: uuid.UUID, user_id: uuid.UUID
    ) -> Optional[EventAttendee]:
        result = await self.db.execute(
            select(EventAttendee).where(
                EventAttendee.event_id == event_id,
                EventAttendee.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()

    async def count_by_event(self, event_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count()).select_from(EventAttendee).where(
                EventAttendee.event_id == event_id
            )
        )
        return result.scalar_one()

    async def count_by_event_and_status(
        self, event_id: uuid.UUID, status: AttendeeStatus
    ) -> int:
        result = await self.db.execute(
            select(func.count()).select_from(EventAttendee).where(
                EventAttendee.event_id == event_id,
                EventAttendee.status == status,
            )
        )
        return result.scalar_one()
