from __future__ import annotations

import math
import secrets
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func, or_, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import BadRequestException, ForbiddenException, NotFoundException
from app.models.business import Business
from app.models.promotion import Promotion
from app.models.review import Review as ReviewModel
from app.repositories.business_repository import BusinessRepository
from app.repositories.promotion_repository import PromotionRepository
from app.repositories.review_repository import ReviewRepository
from app.schemas.business import (
    BusinessCreate,
    BusinessListResponse,
    BusinessResponse,
    BusinessUpdate,
    PromotionCreate,
    PromotionResponse,
)
from app.schemas.common import PaginatedResponse
from app.schemas.review import ReviewResponse
from app.services.base import BaseService


class BusinessService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.business_repo = self._get_repo(BusinessRepository)
        self.promotion_repo = self._get_repo(PromotionRepository)
        self.review_repo = self._get_repo(ReviewRepository)

    async def create_business(
        self, data: BusinessCreate, owner_id: UUID
    ) -> Business:
        slug = data.name.lower().replace(" ", "-").replace("_", "-")
        slug = "".join(c for c in slug if c.isalnum() or c == "-")
        existing = await self.business_repo.get_by_slug(slug)
        if existing:
            slug = f"{slug}-{secrets.token_hex(3)}"

        business = await self.business_repo.create(
            name=data.name,
            slug=slug,
            description=data.description or "",
            category_id=data.category_id,
            owner_id=owner_id,
            email=data.email or "",
            phone=data.phone or "",
            website=data.website,
            address=data.address,
            city=data.city,
            state=data.state,
            country=data.country,
            zip_code=data.zip_code or "",
            latitude=data.latitude or 0.0,
            longitude=data.longitude or 0.0,
            business_hours=data.business_hours,
            social_links=data.social_links,
            special_offers=data.special_offers or [],
        )
        await self.commit_and_refresh(business)
        return business

    async def update_business(
        self, business_id: UUID, data: BusinessUpdate, user_id: UUID
    ) -> Business:
        business = await self.business_repo.get_by_id(business_id)
        if not business:
            raise NotFoundException("Business not found")
        if business.owner_id != user_id:
            raise ForbiddenException("Not authorized to update this business")

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(business, key):
                setattr(business, key, value)

        await self.db.commit()
        await self.db.refresh(business)
        return business

    async def get_business(self, business_id_or_slug: str) -> BusinessResponse:
        try:
            uuid_val = UUID(business_id_or_slug)
            business = await self.business_repo.get_by_id(uuid_val)
        except (ValueError, AttributeError):
            business = await self.business_repo.get_by_slug(business_id_or_slug)

        if not business:
            raise NotFoundException("Business not found")

        return BusinessResponse.model_validate(business)

    async def search_businesses(
        self,
        query: str,
        page: int,
        page_size: int,
        filters: Optional[dict] = None,
    ) -> BusinessListResponse:
        conditions = [
            Business.status == "ACTIVE",
            or_(
                Business.name.ilike(f"%{query}%"),
                Business.description.ilike(f"%{query}%"),
                Business.city.ilike(f"%{query}%"),
            ),
        ]

        if filters:
            if filters.get("category_id"):
                conditions.append(Business.category_id == UUID(filters["category_id"]))
            if filters.get("city"):
                conditions.append(Business.city.ilike(f"%{filters['city']}%"))
            if filters.get("is_verified"):
                conditions.append(Business.is_verified.is_(True))

        stmt = (
            select(Business)
            .where(and_(*conditions))
            .options(joinedload(Business.owner), joinedload(Business.category))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Business.is_verified), desc(Business.average_rating))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Business.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return BusinessListResponse(
            items=[BusinessResponse.model_validate(b) for b in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_nearby_businesses(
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
            Business.status == "ACTIVE",
            Business.latitude >= lat - lat_diff,
            Business.latitude <= lat + lat_diff,
            Business.longitude >= lng - lng_diff,
            Business.longitude <= lng + lng_diff,
        ]

        stmt = (
            select(Business)
            .where(and_(*conditions))
            .options(joinedload(Business.owner), joinedload(Business.category))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Business.average_rating))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Business.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[BusinessResponse.model_validate(b) for b in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_featured_businesses(self, limit: int) -> list:
        stmt = (
            select(Business)
            .where(
                and_(
                    Business.is_featured.is_(True),
                    Business.status == "ACTIVE",
                )
            )
            .options(joinedload(Business.owner), joinedload(Business.category))
            .limit(limit)
            .order_by(desc(Business.average_rating))
        )
        result = await self.db.execute(stmt)
        businesses = result.unique().scalars().all()
        return [BusinessResponse.model_validate(b) for b in businesses]

    async def verify_business(
        self, business_id: UUID, verified: bool = True
    ) -> None:
        business = await self.business_repo.get_by_id(business_id)
        if not business:
            raise NotFoundException("Business not found")

        business.is_verified = verified
        await self.db.commit()

    async def follow_business(self, user_id: UUID, business_id: UUID) -> None:
        business = await self.business_repo.get_by_id(business_id)
        if not business:
            raise NotFoundException("Business not found")

        business.follower_count += 1
        await self.db.commit()

    async def unfollow_business(self, user_id: UUID, business_id: UUID) -> None:
        business = await self.business_repo.get_by_id(business_id)
        if not business:
            raise NotFoundException("Business not found")

        business.follower_count = max(0, business.follower_count - 1)
        await self.db.commit()

    async def create_promotion(
        self, business_id: UUID, data: PromotionCreate, owner_id: UUID
    ) -> Promotion:
        business = await self.business_repo.get_by_id(business_id)
        if not business:
            raise NotFoundException("Business not found")
        if business.owner_id != owner_id:
            raise ForbiddenException("Not authorized to create promotions")

        promotion = await self.promotion_repo.create(
            business_id=business_id,
            title=data.title,
            description=data.description,
            discount_percentage=(
                float(data.discount_percentage) if data.discount_percentage else None
            ),
            start_date=data.start_date,
            end_date=data.end_date,
            image_url=data.image_url,
            terms_conditions=data.terms_conditions,
        )
        await self.commit_and_refresh(promotion)
        return promotion

    async def update_promotion(
        self, promotion_id: UUID, data: Any, owner_id: UUID
    ) -> Promotion:
        promotion = await self.promotion_repo.get_by_id(promotion_id)
        if not promotion:
            raise NotFoundException("Promotion not found")

        business = await self.business_repo.get_by_id(promotion.business_id)
        if business.owner_id != owner_id:
            raise ForbiddenException("Not authorized to update this promotion")

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(promotion, key):
                setattr(promotion, key, value)

        await self.db.commit()
        await self.db.refresh(promotion)
        return promotion

    async def delete_promotion(self, promotion_id: UUID, owner_id: UUID) -> None:
        promotion = await self.promotion_repo.get_by_id(promotion_id)
        if not promotion:
            raise NotFoundException("Promotion not found")

        business = await self.business_repo.get_by_id(promotion.business_id)
        if business.owner_id != owner_id:
            raise ForbiddenException("Not authorized to delete this promotion")

        await self.db.delete(promotion)
        await self.db.commit()

    async def get_business_reviews(
        self, business_id: UUID, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(ReviewModel)
            .where(
                and_(
                    ReviewModel.entity_type == "BUSINESS",
                    ReviewModel.entity_id == business_id,
                )
            )
            .options(joinedload(ReviewModel.reviewer))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(ReviewModel.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(ReviewModel.id)).where(
            and_(
                ReviewModel.entity_type == "BUSINESS",
                ReviewModel.entity_id == business_id,
            )
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[ReviewResponse.model_validate(r) for r in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_business_promotions(
        self, business_id: UUID, active_only: bool = True
    ) -> list:
        conditions = [Promotion.business_id == business_id]
        if active_only:
            conditions.append(Promotion.is_active.is_(True))

        stmt = (
            select(Promotion)
            .where(and_(*conditions))
            .order_by(desc(Promotion.created_at))
        )
        result = await self.db.execute(stmt)
        promotions = result.scalars().all()
        return [PromotionResponse.model_validate(p) for p in promotions]
