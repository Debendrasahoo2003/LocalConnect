from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    ForeignKey,
    Index,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Wishlist(Base):
    __tablename__ = "wishlists"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    listing_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("marketplace_listings.id")
    )

    user: Mapped[User] = relationship()
    listing: Mapped[MarketplaceListing] = relationship(
        back_populates="wishlist_users"
    )

    __table_args__ = (
        UniqueConstraint(
            "user_id", "listing_id", name="uq_wishlist"
        ),
        Index("ix_wishlists_user_id", "user_id"),
        Index("ix_wishlists_listing_id", "listing_id"),
    )



from app.models.user import User
from app.models.marketplace_listing import MarketplaceListing
