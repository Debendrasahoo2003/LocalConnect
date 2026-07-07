from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import ListingCondition, ListingStatus, ModerationStatus


class MarketplaceListing(Base):
    __tablename__ = "marketplace_listings"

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
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    original_price: Mapped[Decimal | None] = mapped_column(
        Numeric(10, 2), nullable=True
    )
    is_negotiable: Mapped[bool] = mapped_column(Boolean, default=False)
    condition: Mapped[ListingCondition] = mapped_column(
        Enum(ListingCondition, create_type=False)
    )
    category_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("categories.id")
    )
    seller_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    neighborhood_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("neighborhoods.id"), nullable=True
    )
    status: Mapped[ListingStatus] = mapped_column(
        Enum(ListingStatus, create_type=False), default=ListingStatus.ACTIVE
    )
    location_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    location_lng: Mapped[float | None] = mapped_column(Float, nullable=True)
    location_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(100), nullable=True)
    zip_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    wishlist_count: Mapped[int] = mapped_column(Integer, default=0)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    expires_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    moderation_status: Mapped[ModerationStatus] = mapped_column(
        Enum(ModerationStatus, create_type=False),
        default=ModerationStatus.PENDING,
    )

    seller: Mapped[User] = relationship(back_populates="marketplace_listings")
    category: Mapped[Category] = relationship()
    neighborhood: Mapped[Neighborhood | None] = relationship()
    images: Mapped[list[MarketplaceImage]] = relationship(back_populates="listing")
    reviews: Mapped[list[Review]] = relationship(
        primaryjoin="and_(Review.entity_id == MarketplaceListing.id, Review.entity_type == 'MARKETPLACE_SELLER')",
        viewonly=True,
    )
    wishlist_users: Mapped[list[Wishlist]] = relationship(back_populates="listing")
    offers: Mapped[list[Offer]] = relationship(back_populates="listing")

    __table_args__ = (
        Index("ix_marketplace_listings_seller_id", "seller_id"),
        Index("ix_marketplace_listings_category_id", "category_id"),
        Index("ix_marketplace_listings_status", "status"),
        Index("ix_marketplace_listings_created_at", "created_at"),
        Index("ix_marketplace_listings_moderation_status", "moderation_status"),
        Index("ix_marketplace_listings_neighborhood_id", "neighborhood_id"),
    )



from app.models.user import User
from app.models.category import Category
from app.models.neighborhood import Neighborhood
from app.models.marketplace_image import MarketplaceImage
from app.models.review import Review
from app.models.wishlist import Wishlist
from app.models.offer import Offer
