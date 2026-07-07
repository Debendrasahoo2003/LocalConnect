from __future__ import annotations

import uuid
from decimal import Decimal
from typing import Optional

from sqlalchemy import and_, desc, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import ListingStatus
from app.models.marketplace_listing import MarketplaceListing
from app.models.offer import Offer
from app.models.wishlist import Wishlist
from app.repositories.base import BaseRepository


class MarketplaceRepository(BaseRepository):
    Model = MarketplaceListing

    async def get_by_seller(
        self, seller_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[MarketplaceListing], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(MarketplaceListing)
            .where(MarketplaceListing.seller_id == seller_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(MarketplaceListing)
            .where(MarketplaceListing.seller_id == seller_id)
            .order_by(desc(MarketplaceListing.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_by_category(
        self, category_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[MarketplaceListing], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(MarketplaceListing)
            .where(MarketplaceListing.category_id == category_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(MarketplaceListing)
            .where(MarketplaceListing.category_id == category_id)
            .order_by(desc(MarketplaceListing.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def search_listings(
        self,
        query: str,
        skip: int,
        limit: int,
        filters: dict = None,
    ) -> tuple[list[MarketplaceListing], int]:
        search_filter = or_(
            MarketplaceListing.title.ilike(f"%{query}%"),
            MarketplaceListing.description.ilike(f"%{query}%"),
        )

        if filters:
            for key, value in filters.items():
                if hasattr(MarketplaceListing, key):
                    col = getattr(MarketplaceListing, key)
                    search_filter = and_(search_filter, col == value)

        base_filter = and_(
            search_filter,
            MarketplaceListing.status == ListingStatus.ACTIVE,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(MarketplaceListing)
            .where(base_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(MarketplaceListing)
            .where(base_filter)
            .order_by(desc(MarketplaceListing.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_nearby_listings(
        self,
        lat: float,
        lng: float,
        radius_km: float,
        skip: int,
        limit: int,
    ) -> tuple[list[MarketplaceListing], int]:
        lat_rad = func.radians(lat)
        lng_rad = func.radians(lng)
        col_lat = func.radians(MarketplaceListing.location_lat)
        col_lng = func.radians(MarketplaceListing.location_lng)

        haversine = func.acos(
            func.sin(lat_rad) * func.sin(col_lat)
            + func.cos(lat_rad) * func.cos(col_lat) * func.cos(col_lng - lng_rad)
        ) * 6371

        distance_filter = and_(
            MarketplaceListing.location_lat.isnot(None),
            MarketplaceListing.location_lng.isnot(None),
            haversine <= radius_km,
            MarketplaceListing.status == ListingStatus.ACTIVE,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(MarketplaceListing)
            .where(distance_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(MarketplaceListing)
            .where(distance_filter)
            .order_by(haversine)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_featured_listings(
        self, skip: int, limit: int
    ) -> tuple[list[MarketplaceListing], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(MarketplaceListing)
            .where(
                MarketplaceListing.is_featured == True,
                MarketplaceListing.status == ListingStatus.ACTIVE,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(MarketplaceListing)
            .where(
                MarketplaceListing.is_featured == True,
                MarketplaceListing.status == ListingStatus.ACTIVE,
            )
            .order_by(desc(MarketplaceListing.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_by_price_range(
        self,
        min_price: Decimal,
        max_price: Decimal,
        skip: int,
        limit: int,
    ) -> tuple[list[MarketplaceListing], int]:
        price_filter = and_(
            MarketplaceListing.price >= min_price,
            MarketplaceListing.price <= max_price,
            MarketplaceListing.status == ListingStatus.ACTIVE,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(MarketplaceListing)
            .where(price_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(MarketplaceListing)
            .where(price_filter)
            .order_by(MarketplaceListing.price)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def mark_as_sold(self, listing_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(MarketplaceListing).where(MarketplaceListing.id == listing_id)
        )
        listing = result.scalar_one_or_none()
        if not listing:
            return False
        listing.status = ListingStatus.SOLD
        await self.db.flush()
        return True

    async def get_active_listings(
        self, skip: int, limit: int
    ) -> tuple[list[MarketplaceListing], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(MarketplaceListing)
            .where(MarketplaceListing.status == ListingStatus.ACTIVE)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(MarketplaceListing)
            .where(MarketplaceListing.status == ListingStatus.ACTIVE)
            .order_by(desc(MarketplaceListing.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def increment_wishlist_count(self, listing_id: uuid.UUID) -> None:
        await self.db.execute(
            update(MarketplaceListing)
            .where(MarketplaceListing.id == listing_id)
            .values(wishlist_count=MarketplaceListing.wishlist_count + 1)
        )
        await self.db.flush()

    async def decrement_wishlist_count(self, listing_id: uuid.UUID) -> None:
        await self.db.execute(
            update(MarketplaceListing)
            .where(MarketplaceListing.id == listing_id)
            .values(wishlist_count=MarketplaceListing.wishlist_count - 1)
        )
        await self.db.flush()

    async def get_offers_for_listing(
        self, listing_id: uuid.UUID
    ) -> list[Offer]:
        result = await self.db.execute(
            select(Offer)
            .where(Offer.listing_id == listing_id)
            .order_by(desc(Offer.created_at))
        )
        return list(result.scalars().all())

    async def get_offers_by_buyer(self, buyer_id: uuid.UUID) -> list[Offer]:
        result = await self.db.execute(
            select(Offer)
            .where(Offer.buyer_id == buyer_id)
            .order_by(desc(Offer.created_at))
        )
        return list(result.scalars().all())

    async def create_offer(self, **kwargs) -> Offer:
        offer = Offer(**kwargs)
        self.db.add(offer)
        await self.db.flush()
        await self.db.refresh(offer)
        return offer

    async def update_offer(
        self, offer_id: uuid.UUID, **kwargs
    ) -> Optional[Offer]:
        result = await self.db.execute(
            select(Offer).where(Offer.id == offer_id)
        )
        offer = result.scalar_one_or_none()
        if not offer:
            return None
        for key, value in kwargs.items():
            if hasattr(offer, key):
                setattr(offer, key, value)
        await self.db.flush()
        await self.db.refresh(offer)
        return offer

    async def add_to_wishlist(
        self, user_id: uuid.UUID, listing_id: uuid.UUID
    ) -> Wishlist:
        wishlist = Wishlist(user_id=user_id, listing_id=listing_id)
        self.db.add(wishlist)
        await self.db.flush()
        await self.db.refresh(wishlist)
        return wishlist

    async def remove_from_wishlist(
        self, user_id: uuid.UUID, listing_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(Wishlist).where(
                Wishlist.user_id == user_id,
                Wishlist.listing_id == listing_id,
            )
        )
        wishlist = result.scalar_one_or_none()
        if not wishlist:
            return False
        await self.db.delete(wishlist)
        await self.db.flush()
        return True

    async def is_in_wishlist(
        self, user_id: uuid.UUID, listing_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(
                select(Wishlist)
                .where(
                    Wishlist.user_id == user_id,
                    Wishlist.listing_id == listing_id,
                )
                .exists()
            )
        )
        return result.scalar_one()

    async def get_user_wishlist(
        self, user_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Wishlist], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Wishlist)
            .where(Wishlist.user_id == user_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Wishlist)
            .where(Wishlist.user_id == user_id)
            .order_by(desc(Wishlist.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total
