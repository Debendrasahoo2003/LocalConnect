from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Index,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import AttendeeStatus


class EventAttendee(Base):
    __tablename__ = "event_attendees"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    event_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("events.id")
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    status: Mapped[AttendeeStatus] = mapped_column(
        Enum(AttendeeStatus, create_type=False)
    )
    responded_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow
    )
    invited_by_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )

    event: Mapped[Event] = relationship(back_populates="attendees")
    user: Mapped[User] = relationship()
    invited_by: Mapped[User | None] = relationship(
        foreign_keys=[invited_by_id]
    )

    __table_args__ = (
        UniqueConstraint(
            "event_id", "user_id", name="uq_event_attendee"
        ),
        Index("ix_event_attendees_event_id", "event_id"),
        Index("ix_event_attendees_user_id", "user_id"),
    )



from app.models.event import Event
from app.models.user import User
