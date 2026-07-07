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
from app.models.enums import AlertStatus, AlertType, Severity


class SafetyAlert(Base):
    __tablename__ = "safety_alerts"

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
    alert_type: Mapped[AlertType] = mapped_column(
        Enum(AlertType, create_type=False)
    )
    severity: Mapped[Severity] = mapped_column(
        Enum(Severity, create_type=False)
    )
    location_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    address: Mapped[str | None] = mapped_column(String(500), nullable=True)
    neighborhood_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("neighborhoods.id"), nullable=True
    )
    reporter_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    status: Mapped[AlertStatus] = mapped_column(
        Enum(AlertStatus, create_type=False), default=AlertStatus.REPORTED
    )
    is_anonymous: Mapped[bool] = mapped_column(Boolean, default=False)
    image_urls: Mapped[list] = mapped_column(JSON, default=list)
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    resolution_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    resolved_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    reporter: Mapped[User] = relationship()
    neighborhood: Mapped[Neighborhood | None] = relationship()

    __table_args__ = (
        Index("ix_safety_alerts_reporter_id", "reporter_id"),
        Index("ix_safety_alerts_neighborhood_id", "neighborhood_id"),
        Index("ix_safety_alerts_alert_type", "alert_type"),
        Index("ix_safety_alerts_severity", "severity"),
        Index("ix_safety_alerts_status", "status"),
        Index("ix_safety_alerts_created_at", "created_at"),
    )



from app.models.user import User
from app.models.neighborhood import Neighborhood
