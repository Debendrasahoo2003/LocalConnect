from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import AttendeeStatus, EventStatus
from app.models.event import Event
from app.models.event_attendee import EventAttendee
from app.repositories.base import BaseRepository


class EventRepository(BaseRepository):
    Model = Event

    async def get_by_organizer(
        self, organizer_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Event], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Event)
            .where(Event.organizer_id == organizer_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Event)
            .where(Event.organizer_id == organizer_id)
            .order_by(desc(Event.start_date))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_by_neighborhood(
        self, neighborhood_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Event], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Event)
            .where(Event.neighborhood_id == neighborhood_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Event)
            .where(Event.neighborhood_id == neighborhood_id)
            .order_by(desc(Event.start_date))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def search_events(
        self,
        query: str,
        skip: int,
        limit: int,
        filters: dict = None,
    ) -> tuple[list[Event], int]:
        search_filter = or_(
            Event.title.ilike(f"%{query}%"),
            Event.description.ilike(f"%{query}%"),
        )

        if filters:
            for key, value in filters.items():
                if hasattr(Event, key):
                    col = getattr(Event, key)
                    search_filter = and_(search_filter, col == value)

        base_filter = and_(
            search_filter,
            Event.status == EventStatus.PUBLISHED,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Event)
            .where(base_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Event)
            .where(base_filter)
            .order_by(desc(Event.start_date))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_nearby_events(
        self,
        lat: float,
        lng: float,
        radius_km: float,
        skip: int,
        limit: int,
    ) -> tuple[list[Event], int]:
        lat_rad = func.radians(lat)
        lng_rad = func.radians(lng)
        col_lat = func.radians(Event.latitude)
        col_lng = func.radians(Event.longitude)

        haversine = func.acos(
            func.sin(lat_rad) * func.sin(col_lat)
            + func.cos(lat_rad) * func.cos(col_lat) * func.cos(col_lng - lng_rad)
        ) * 6371

        distance_filter = and_(
            Event.latitude.isnot(None),
            Event.longitude.isnot(None),
            haversine <= radius_km,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Event)
            .where(distance_filter, Event.status == EventStatus.PUBLISHED)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Event)
            .where(distance_filter, Event.status == EventStatus.PUBLISHED)
            .order_by(haversine)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_upcoming_events(
        self, skip: int, limit: int
    ) -> tuple[list[Event], int]:
        now = datetime.utcnow()

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Event)
            .where(
                Event.start_date >= now,
                Event.status == EventStatus.PUBLISHED,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Event)
            .where(
                Event.start_date >= now,
                Event.status == EventStatus.PUBLISHED,
            )
            .order_by(Event.start_date)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_featured_events(
        self, skip: int, limit: int
    ) -> tuple[list[Event], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Event)
            .where(
                Event.is_featured == True,
                Event.status == EventStatus.PUBLISHED,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Event)
            .where(
                Event.is_featured == True,
                Event.status == EventStatus.PUBLISHED,
            )
            .order_by(desc(Event.start_date))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_events_by_date_range(
        self,
        start: datetime,
        end: datetime,
        skip: int,
        limit: int,
    ) -> tuple[list[Event], int]:
        date_filter = and_(
            Event.start_date >= start,
            Event.end_date <= end,
            Event.status == EventStatus.PUBLISHED,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Event)
            .where(date_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Event)
            .where(date_filter)
            .order_by(Event.start_date)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_user_events(
        self,
        user_id: uuid.UUID,
        status: str = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Event], int]:
        from app.models.event_attendee import EventAttendee

        user_event_ids = (
            select(EventAttendee.event_id)
            .where(EventAttendee.user_id == user_id)
        )
        if status:
            user_event_ids = user_event_ids.where(
                EventAttendee.status == status
            )

        events_query = select(Event).where(
            Event.id.in_(user_event_ids)
        )

        count_result = await self.db.execute(
            select(func.count()).select_from(events_query.subquery())
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            events_query
            .order_by(desc(Event.start_date))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def rsvp(
        self,
        event_id: uuid.UUID,
        user_id: uuid.UUID,
        status: str,
        invited_by: uuid.UUID = None,
    ) -> EventAttendee:
        attendee = EventAttendee(
            event_id=event_id,
            user_id=user_id,
            status=status,
            invited_by_id=invited_by,
        )
        self.db.add(attendee)
        await self.db.flush()
        await self.db.refresh(attendee)
        return attendee

    async def update_rsvp(
        self,
        event_id: uuid.UUID,
        user_id: uuid.UUID,
        status: str,
    ) -> Optional[EventAttendee]:
        result = await self.db.execute(
            select(EventAttendee).where(
                EventAttendee.event_id == event_id,
                EventAttendee.user_id == user_id,
            )
        )
        attendee = result.scalar_one_or_none()
        if not attendee:
            return None
        attendee.status = status
        attendee.responded_at = datetime.utcnow()
        await self.db.flush()
        await self.db.refresh(attendee)
        return attendee

    async def get_attendees(
        self,
        event_id: uuid.UUID,
        status: str = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[EventAttendee], int]:
        filters = [EventAttendee.event_id == event_id]
        if status:
            filters.append(EventAttendee.status == status)

        count_result = await self.db.execute(
            select(func.count())
            .select_from(EventAttendee)
            .where(and_(*filters))
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(EventAttendee)
            .where(and_(*filters))
            .order_by(desc(EventAttendee.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_rsvp_count(
        self, event_id: uuid.UUID, status: str = None
    ) -> int:
        filters = [EventAttendee.event_id == event_id]
        if status:
            filters.append(EventAttendee.status == status)

        result = await self.db.execute(
            select(func.count())
            .select_from(EventAttendee)
            .where(and_(*filters))
        )
        return result.scalar_one()

    async def is_attending(
        self, event_id: uuid.UUID, user_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(
                select(EventAttendee)
                .where(
                    EventAttendee.event_id == event_id,
                    EventAttendee.user_id == user_id,
                )
                .exists()
            )
        )
        return result.scalar_one()
