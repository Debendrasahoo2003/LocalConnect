from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func, or_, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import BadRequestException, ForbiddenException, NotFoundException
from app.models.enums import AttendeeStatus, EventStatus
from app.models.event import Event
from app.models.event_attendee import EventAttendee
from app.repositories.event_repository import EventRepository
from app.repositories.event_attendee_repository import EventAttendeeRepository
from app.schemas.common import PaginatedResponse
from app.schemas.event import (
    EventCreate,
    EventListResponse,
    EventResponse,
    EventUpdate,
    EventAttendeeResponse,
)
from app.services.base import BaseService


class EventService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.event_repo = self._get_repo(EventRepository)
        self.attendee_repo = self._get_repo(EventAttendeeRepository)

    async def create_event(self, data: EventCreate, organizer_id: UUID) -> Event:
        event = await self.event_repo.create(
            title=data.title,
            description=data.description,
            organizer_id=organizer_id,
            neighborhood_id=data.neighborhood_id,
            category=data.category.value,
            event_type=data.event_type.value,
            location_name=data.location_name,
            address=data.address,
            latitude=data.latitude,
            longitude=data.longitude,
            start_date=data.start_date,
            end_date=data.end_date,
            cover_image_url=data.cover_image_url,
            max_attendees=data.max_attendees,
            is_recurring=data.is_recurring,
            recurring_pattern=data.recurring_pattern,
            tags=data.tags or [],
        )
        await self.commit_and_refresh(event)

        attendee = EventAttendee(
            event_id=event.id,
            user_id=organizer_id,
            status=AttendeeStatus.GOING,
        )
        self.db.add(attendee)
        await self.db.commit()

        return event

    async def update_event(
        self, event_id: UUID, data: EventUpdate, user_id: UUID
    ) -> Event:
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundException("Event not found")
        if event.organizer_id != user_id:
            raise ForbiddenException("Not authorized to update this event")

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(event, key):
                setattr(event, key, value)

        await self.db.commit()
        await self.db.refresh(event)
        return event

    async def get_event(
        self, event_id: UUID, user_id: Optional[UUID] = None
    ) -> EventResponse:
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundException("Event not found")

        event.view_count += 1
        await self.db.commit()

        response = EventResponse.model_validate(event)

        if user_id:
            attendee = await self.attendee_repo.get_by_event_and_user(
                event_id, user_id
            )
            if attendee:
                response.user_rsvp_status = attendee.status.value

        return response

    async def delete_event(self, event_id: UUID, user_id: UUID) -> None:
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundException("Event not found")
        if event.organizer_id != user_id:
            raise ForbiddenException("Not authorized to delete this event")

        event.status = EventStatus.CANCELLED
        await self.db.commit()

    async def search_events(
        self,
        query: str,
        page: int,
        page_size: int,
        filters: Optional[dict] = None,
    ) -> EventListResponse:
        conditions = [
            Event.status == EventStatus.PUBLISHED,
            or_(
                Event.title.ilike(f"%{query}%"),
                Event.description.ilike(f"%{query}%"),
            ),
        ]

        if filters:
            if filters.get("category"):
                conditions.append(Event.category == filters["category"])
            if filters.get("event_type"):
                conditions.append(Event.event_type == filters["event_type"])
            if filters.get("neighborhood_id"):
                conditions.append(
                    Event.neighborhood_id == UUID(filters["neighborhood_id"])
                )

        stmt = (
            select(Event)
            .where(and_(*conditions))
            .options(joinedload(Event.organizer), joinedload(Event.neighborhood))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Event.start_date))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Event.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return EventListResponse(
            items=[EventResponse.model_validate(e) for e in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_nearby_events(
        self,
        lat: float,
        lng: float,
        radius_km: float,
        page: int,
        page_size: int,
    ) -> PaginatedResponse:
        lat_diff = radius_km / 111.0
        lng_diff = radius_km / (111.0 * abs(math.cos(math.radians(lat))) + 0.001)

        conditions = [
            Event.status == EventStatus.PUBLISHED,
            Event.latitude.isnot(None),
            Event.longitude.isnot(None),
            Event.latitude >= lat - lat_diff,
            Event.latitude <= lat + lat_diff,
            Event.longitude >= lng - lng_diff,
            Event.longitude <= lng + lng_diff,
        ]

        stmt = (
            select(Event)
            .where(and_(*conditions))
            .options(joinedload(Event.organizer))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Event.start_date))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Event.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[EventResponse.model_validate(e) for e in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_upcoming_events(
        self, page: int, page_size: int
    ) -> EventListResponse:
        now = datetime.now(timezone.utc)
        conditions = [
            Event.status == EventStatus.PUBLISHED,
            Event.start_date >= now,
        ]

        stmt = (
            select(Event)
            .where(and_(*conditions))
            .options(joinedload(Event.organizer))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(Event.start_date.asc())
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Event.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return EventListResponse(
            items=[EventResponse.model_validate(e) for e in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def rsvp(self, event_id: UUID, user_id: UUID, status: str) -> None:
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundException("Event not found")

        attendee_status = AttendeeStatus[status.upper()]

        existing = await self.attendee_repo.get_by_event_and_user(event_id, user_id)
        if existing:
            if existing.status != attendee_status:
                existing.status = attendee_status
                await self.db.commit()
            return

        if event.max_attendees:
            going_count = await self.attendee_repo.count_by_event_and_status(
                event_id, AttendeeStatus.GOING
            )
            if (
                attendee_status == AttendeeStatus.GOING
                and going_count >= event.max_attendees
            ):
                raise BadRequestException("Event is at maximum capacity")

        attendee = EventAttendee(
            event_id=event_id,
            user_id=user_id,
            status=attendee_status,
        )
        self.db.add(attendee)
        await self.db.commit()

        event.rsvp_count = await self.attendee_repo.count_by_event(event_id)
        if attendee_status == AttendeeStatus.GOING:
            event.going_count = await self.attendee_repo.count_by_event_and_status(
                event_id, AttendeeStatus.GOING
            )
        await self.db.commit()

    async def get_attendees(
        self,
        event_id: UUID,
        page: int,
        page_size: int,
        status: Optional[str] = None,
    ) -> PaginatedResponse:
        conditions = [EventAttendee.event_id == event_id]
        if status:
            conditions.append(EventAttendee.status == AttendeeStatus[status.upper()])

        stmt = (
            select(EventAttendee)
            .where(and_(*conditions))
            .options(joinedload(EventAttendee.user))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(EventAttendee.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(EventAttendee.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        attendee_responses = []
        for a in items:
            user = a.user
            attendee_responses.append(
                EventAttendeeResponse(
                    id=a.id,
                    user_id=a.user_id,
                    username=user.username,
                    full_name=user.full_name,
                    profile_picture_url=user.profile_picture_url,
                    status=a.status.value,
                    created_at=a.created_at,
                )
            )

        return PaginatedResponse(
            items=attendee_responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_user_events(
        self,
        user_id: UUID,
        page: int,
        page_size: int,
        status: Optional[str] = None,
    ) -> PaginatedResponse:
        if status:
            attendee_status = AttendeeStatus[status.upper()]
            stmt = (
                select(Event)
                .join(
                    EventAttendee,
                    and_(
                        EventAttendee.event_id == Event.id,
                        EventAttendee.user_id == user_id,
                        EventAttendee.status == attendee_status,
                    ),
                )
                .options(joinedload(Event.organizer))
                .offset((page - 1) * page_size)
                .limit(page_size)
                .order_by(desc(Event.start_date))
            )
            count_stmt = (
                select(func.count(Event.id))
                .join(
                    EventAttendee,
                    and_(
                        EventAttendee.event_id == Event.id,
                        EventAttendee.user_id == user_id,
                        EventAttendee.status == attendee_status,
                    ),
                )
            )
        else:
            stmt = (
                select(Event)
                .join(
                    EventAttendee,
                    and_(
                        EventAttendee.event_id == Event.id,
                        EventAttendee.user_id == user_id,
                    ),
                )
                .options(joinedload(Event.organizer))
                .offset((page - 1) * page_size)
                .limit(page_size)
                .order_by(desc(Event.start_date))
            )
            count_stmt = (
                select(func.count(Event.id))
                .join(
                    EventAttendee,
                    and_(
                        EventAttendee.event_id == Event.id,
                        EventAttendee.user_id == user_id,
                    ),
                )
            )

        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[EventResponse.model_validate(e) for e in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def cancel_event(self, event_id: UUID, user_id: UUID) -> None:
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundException("Event not found")
        if event.organizer_id != user_id:
            raise ForbiddenException("Not authorized to cancel this event")

        event.status = EventStatus.CANCELLED
        await self.db.commit()
