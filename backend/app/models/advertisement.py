from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    JSON,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import AdPlacement, AdStatus


class Advertisement(Base):
    __tablename__ = "advertisements"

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
    image_url: Mapped[str] = mapped_column(String(500))
    target_url: Mapped[str] = mapped_column(String(500))
    placement: Mapped[AdPlacement] = mapped_column(
        Enum(AdPlacement, create_type=False)
    )
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    budget: Mapped[Decimal | None] = mapped_column(
        Numeric(12, 2), nullable=True
    )
    cost_per_click: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 4), nullable=True
    )
    cost_per_impression: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 4), nullable=True
    )
    total_clicks: Mapped[int] = mapped_column(Integer, default=0)
    total_impressions: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[AdStatus] = mapped_column(
        Enum(AdStatus, create_type=False), default=AdStatus.ACTIVE
    )
    advertiser_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    targeting_criteria: Mapped[dict] = mapped_column(JSON, default=dict)
    is_approved: Mapped[bool] = mapped_column(Boolean, default=False)

    advertiser: Mapped[User | None] = relationship()

    __table_args__ = (
        Index("ix_advertisements_placement", "placement"),
        Index("ix_advertisements_status", "status"),
        Index("ix_advertisements_advertiser_id", "advertiser_id"),
        Index("ix_advertisements_start_date", "start_date"),
        Index("ix_advertisements_end_date", "end_date"),
    )



from app.models.user import User
