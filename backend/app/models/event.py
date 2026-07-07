from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import EventStatus, EventType, ModerationStatus


class Event(Base):
    __tablename__ = "events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    organizer_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    neighborhood_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("neighborhoods.id"), nullable=True
    )
    category: Mapped[str | None] = mapped_column(String(100), nullable=True)
    event_type: Mapped[EventType] = mapped_column(
        Enum(EventType, create_type=False)
    )
    location_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    latitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    longitude: Mapped[float | None] = mapped_column(Float, nullable=True)
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    cover_image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    max_attendees: Mapped[int | None] = mapped_column(Integer, nullable=True)
    is_recurring: Mapped[bool] = mapped_column(Boolean, default=False)
    recurring_pattern: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    status: Mapped[EventStatus] = mapped_column(
        Enum(EventStatus, create_type=False), default=EventStatus.PUBLISHED
    )
    rsvp_count: Mapped[int] = mapped_column(Integer, default=0)
    interested_count: Mapped[int] = mapped_column(Integer, default=0)
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    moderation_status: Mapped[ModerationStatus] = mapped_column(
        Enum(ModerationStatus, create_type=False),
        default=ModerationStatus.PENDING,
    )
    tags: Mapped[list] = mapped_column(JSON, default=list)

    organizer: Mapped[User] = relationship(back_populates="events_created")
    neighborhood: Mapped[Neighborhood | None] = relationship(
        back_populates="events"
    )
    attendees: Mapped[list[EventAttendee]] = relationship(back_populates="event")

    __table_args__ = (
        Index("ix_events_organizer_id", "organizer_id"),
        Index("ix_events_neighborhood_id", "neighborhood_id"),
        Index("ix_events_status", "status"),
        Index("ix_events_start_date", "start_date"),
        Index("ix_events_moderation_status", "moderation_status"),
    )



from app.models.user import User
from app.models.neighborhood import Neighborhood
from app.models.event_attendee import EventAttendee
