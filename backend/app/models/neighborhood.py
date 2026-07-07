from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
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


class Neighborhood(Base):
    __tablename__ = "neighborhoods"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    name: Mapped[str] = mapped_column(String(255))
    slug: Mapped[str] = mapped_column(String(255), unique=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    cover_image_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    city: Mapped[str] = mapped_column(String(100))
    state: Mapped[str] = mapped_column(String(100))
    country: Mapped[str] = mapped_column(String(100))
    zip_code: Mapped[str] = mapped_column(String(20))
    boundary_coordinates: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    is_private: Mapped[bool] = mapped_column(Boolean, default=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    member_count: Mapped[int] = mapped_column(Integer, default=0)
    post_count: Mapped[int] = mapped_column(Integer, default=0)
    rules: Mapped[list] = mapped_column(JSON, default=list)
    created_by_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    moderation_settings: Mapped[dict] = mapped_column(JSON, default=dict)

    creator: Mapped[User] = relationship()
    residents: Mapped[list[User]] = relationship(back_populates="neighborhood")
    members: Mapped[list[NeighborhoodMember]] = relationship(back_populates="neighborhood")
    posts: Mapped[list[Post]] = relationship(back_populates="neighborhood")
    events: Mapped[list[Event]] = relationship(back_populates="neighborhood")
    announcements: Mapped[list[Announcement]] = relationship(back_populates="neighborhood")
    polls: Mapped[list[Poll]] = relationship(
        secondary="posts",
        primaryjoin="Neighborhood.id == Post.neighborhood_id",
        secondaryjoin="Post.id == Poll.post_id",
        viewonly=True,
    )

    __table_args__ = (
        Index("ix_neighborhoods_slug", "slug"),
        Index("ix_neighborhoods_city_state", "city", "state"),
        Index("ix_neighborhoods_created_by_id", "created_by_id"),
    )



from app.models.user import User
from app.models.neighborhood_member import NeighborhoodMember
from app.models.post import Post
from app.models.event import Event
from app.models.announcement import Announcement
from app.models.poll import Poll
