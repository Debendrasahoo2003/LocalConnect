from __future__ import annotations

import math
from decimal import Decimal
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func, or_, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import BadRequestException, ForbiddenException, NotFoundException
from app.models.enums import (
    ListingStatus,
    OfferStatus,
    ReportEntityType,
)
from app.models.marketplace_listing import MarketplaceListing
from app.models.marketplace_image import MarketplaceImage
from app.models.offer import Offer
from app.models.wishlist import Wishlist
from app.repositories.marketplace_repository import MarketplaceRepository
from app.repositories.offer_repository import OfferRepository
from app.repositories.wishlist_repository import WishlistRepository
from app.repositories.report_repository import ReportRepository
from app.schemas.common import PaginatedResponse
from app.schemas.marketplace import (
    MarketplaceListingCreate,
    MarketplaceListingListResponse,
    MarketplaceListingResponse,
    MarketplaceListingUpdate,
    OfferResponse,
)
from app.services.base import BaseService


class MarketplaceService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.listing_repo = self._get_repo(MarketplaceRepository)
        self.offer_repo = self._get_repo(OfferRepository)
        self.wishlist_repo = self._get_repo(WishlistRepository)
        self.report_repo = self._get_repo(ReportRepository)

    async def create_listing(
        self,
        data: MarketplaceListingCreate,
        seller_id: UUID,
        images: Optional[list] = None,
    ) -> MarketplaceListing:
        listing = await self.listing_repo.create(
            title=data.title,
            description=data.description,
            price=Decimal(str(data.price)),
            original_price=Decimal(str(data.original_price)) if data.original_price else None,
            is_negotiable=data.is_negotiable,
            condition=data.condition.value,
            category_id=data.category_id,
            seller_id=seller_id,
            neighborhood_id=data.neighborhood_id,
            location_lat=data.location_lat,
            location_lng=data.location_lng,
            location_name=data.location_name,
            city=data.city,
            state=data.state,
            zip_code=data.zip_code,
        )
        await self.commit_and_refresh(listing)

        if images:
            for i, img_url in enumerate(images):
                img = MarketplaceImage(
                    listing_id=listing.id,
                    image_url=img_url,
                    thumbnail_url=img_url,
                    sort_order=i,
                    is_primary=(i == 0),
                )
                self.db.add(img)
            await self.db.commit()

        return listing

    async def update_listing(
        self,
        listing_id: UUID,
        data: MarketplaceListingUpdate,
        user_id: UUID,
    ) -> MarketplaceListing:
        listing = await self.listing_repo.get_by_id(listing_id)
        if not listing:
            raise NotFoundException("Listing not found")
        if listing.seller_id != user_id:
            raise ForbiddenException("Not authorized to update this listing")

        update_data = data.model_dump(exclude_unset=True)
        if "price" in update_data and update_data["price"] is not None:
            update_data["price"] = Decimal(str(update_data["price"]))
        if "original_price" in update_data and update_data["original_price"] is not None:
            update_data["original_price"] = Decimal(str(update_data["original_price"]))

        for key, value in update_data.items():
            if hasattr(listing, key):
                setattr(listing, key, value)

        await self.db.commit()
        await self.db.refresh(listing)
        return listing

    async def get_listing(
        self,
        listing_id: UUID,
        user_id: Optional[UUID] = None,
    ) -> MarketplaceListingResponse:
        listing = await self.listing_repo.get_by_id(listing_id)
        if not listing:
            raise NotFoundException("Listing not found")

        listing.view_count += 1
        await self.db.commit()

        response = MarketplaceListingResponse.model_validate(listing)

        if user_id:
            wishlist = await self.wishlist_repo.get_by_user_and_listing(
                user_id, listing_id
            )
            response.is_in_wishlist = wishlist is not None

        return response

    async def delete_listing(self, listing_id: UUID, user_id: UUID) -> None:
        listing = await self.listing_repo.get_by_id(listing_id)
        if not listing:
            raise NotFoundException("Listing not found")
        if listing.seller_id != user_id:
            raise ForbiddenException("Not authorized to delete this listing")

        listing.status = ListingStatus.DELETED
        await self.db.commit()

    async def search_listings(
        self,
        query: str,
        page: int,
        page_size: int,
        filters: Optional[dict] = None,
    ) -> MarketplaceListingListResponse:
        conditions = [
            ListingStatus.ACTIVE,
            or_(
                MarketplaceListing.title.ilike(f"%{query}%"),
                MarketplaceListing.description.ilike(f"%{query}%"),
            ),
        ]

        if filters:
            if filters.get("category_id"):
                conditions.append(
                    MarketplaceListing.category_id == UUID(filters["category_id"])
                )
            if filters.get("condition"):
                conditions.append(MarketplaceListing.condition == filters["condition"])
            if filters.get("min_price"):
                conditions.append(MarketplaceListing.price >= Decimal(str(filters["min_price"])))
            if filters.get("max_price"):
                conditions.append(MarketplaceListing.price <= Decimal(str(filters["max_price"])))
            if filters.get("is_negotiable") is not None:
                conditions.append(
                    MarketplaceListing.is_negotiable == filters["is_negotiable"]
                )

        stmt = (
            select(MarketplaceListing)
            .where(and_(*conditions))
            .options(
                joinedload(MarketplaceListing.seller),
                joinedload(MarketplaceListing.images),
                joinedload(MarketplaceListing.category),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(MarketplaceListing.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(MarketplaceListing.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return MarketplaceListingListResponse(
            items=[MarketplaceListingResponse.model_validate(i) for i in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_nearby_listings(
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
            MarketplaceListing.status == ListingStatus.ACTIVE,
            MarketplaceListing.location_lat.isnot(None),
            MarketplaceListing.location_lng.isnot(None),
            MarketplaceListing.location_lat >= lat - lat_diff,
            MarketplaceListing.location_lat <= lat + lat_diff,
            MarketplaceListing.location_lng >= lng - lng_diff,
            MarketplaceListing.location_lng <= lng + lng_diff,
        ]

        stmt = (
            select(MarketplaceListing)
            .where(and_(*conditions))
            .options(
                joinedload(MarketplaceListing.seller),
                joinedload(MarketplaceListing.images),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(MarketplaceListing.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(MarketplaceListing.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[MarketplaceListingResponse.model_validate(i) for i in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_user_listings(
        self, user_id: UUID, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(MarketplaceListing)
            .where(
                and_(
                    MarketplaceListing.seller_id == user_id,
                    MarketplaceListing.status != ListingStatus.DELETED,
                )
            )
            .options(
                joinedload(MarketplaceListing.seller),
                joinedload(MarketplaceListing.images),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(MarketplaceListing.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(MarketplaceListing.id)).where(
            and_(
                MarketplaceListing.seller_id == user_id,
                MarketplaceListing.status != ListingStatus.DELETED,
            )
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[MarketplaceListingResponse.model_validate(i) for i in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def mark_as_sold(self, listing_id: UUID, user_id: UUID) -> None:
        listing = await self.listing_repo.get_by_id(listing_id)
        if not listing:
            raise NotFoundException("Listing not found")
        if listing.seller_id != user_id:
            raise ForbiddenException("Not authorized to mark as sold")

        listing.status = ListingStatus.SOLD
        await self.db.commit()

    async def make_offer(
        self,
        listing_id: UUID,
        buyer_id: UUID,
        amount: Decimal,
        message: Optional[str] = None,
    ) -> Offer:
        listing = await self.listing_repo.get_by_id(listing_id)
        if not listing:
            raise NotFoundException("Listing not found")
        if listing.seller_id == buyer_id:
            raise BadRequestException("Cannot make an offer on your own listing")

        offer = await self.offer_repo.create(
            listing_id=listing_id,
            buyer_id=buyer_id,
            amount=amount,
            message=message,
        )
        await self.commit_and_refresh(offer)
        return offer

    async def respond_to_offer(
        self,
        offer_id: UUID,
        seller_id: UUID,
        status: str,
        counter_amount: Optional[Decimal] = None,
    ) -> Offer:
        offer = await self.offer_repo.get_by_id(offer_id)
        if not offer:
            raise NotFoundException("Offer not found")

        listing = await self.listing_repo.get_by_id(offer.listing_id)
        if not listing or listing.seller_id != seller_id:
            raise ForbiddenException("Not authorized to respond to this offer")

        offer_status = OfferStatus[status.upper()]
        offer.status = offer_status
        if counter_amount is not None:
            offer.counter_amount = counter_amount
            offer.status = OfferStatus.COUNTERED

        await self.db.commit()
        await self.db.refresh(offer)
        return offer

    async def add_to_wishlist(self, user_id: UUID, listing_id: UUID) -> None:
        listing = await self.listing_repo.get_by_id(listing_id)
        if not listing or listing.status != ListingStatus.ACTIVE:
            raise NotFoundException("Listing not found")

        existing = await self.wishlist_repo.get_by_user_and_listing(
            user_id, listing_id
        )
        if existing:
            return

        wishlist = Wishlist(user_id=user_id, listing_id=listing_id)
        self.db.add(wishlist)
        await self.db.commit()

        listing.wishlist_count += 1
        await self.db.commit()

    async def remove_from_wishlist(self, user_id: UUID, listing_id: UUID) -> None:
        wishlist = await self.wishlist_repo.get_by_user_and_listing(
            user_id, listing_id
        )
        if not wishlist:
            return

        await self.db.delete(wishlist)
        await self.db.commit()

        listing = await self.listing_repo.get_by_id(listing_id)
        if listing:
            listing.wishlist_count = max(0, listing.wishlist_count - 1)
            await self.db.commit()

    async def get_wishlist(
        self, user_id: UUID, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(MarketplaceListing)
            .join(Wishlist, Wishlist.listing_id == MarketplaceListing.id)
            .where(Wishlist.user_id == user_id)
            .options(
                joinedload(MarketplaceListing.seller),
                joinedload(MarketplaceListing.images),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Wishlist.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = (
            select(func.count(MarketplaceListing.id))
            .join(Wishlist, Wishlist.listing_id == MarketplaceListing.id)
            .where(Wishlist.user_id == user_id)
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[MarketplaceListingResponse.model_validate(i) for i in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def report_listing(
        self,
        listing_id: UUID,
        reporter_id: UUID,
        reason: str,
    ) -> None:
        listing = await self.listing_repo.get_by_id(listing_id)
        if not listing:
            raise NotFoundException("Listing not found")

        await self.report_repo.create(
            reporter_id=reporter_id,
            entity_type=ReportEntityType.MARKETPLACE,
            entity_id=listing_id,
            reason=reason,
        )
        await self.db.commit()
