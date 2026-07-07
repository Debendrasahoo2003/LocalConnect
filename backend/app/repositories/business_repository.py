from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import and_, desc, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.business import Business
from app.models.enums import BusinessStatus
from app.models.promotion import Promotion
from app.repositories.base import BaseRepository


class BusinessRepository(BaseRepository):
    Model = Business

    async def get_by_slug(self, slug: str) -> Optional[Business]:
        result = await self.db.execute(
            select(Business).where(Business.slug == slug)
        )
        return result.scalar_one_or_none()

    async def get_by_owner(
        self, owner_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Business], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Business)
            .where(Business.owner_id == owner_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Business)
            .where(Business.owner_id == owner_id)
            .order_by(desc(Business.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_by_category(
        self, category_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Business], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Business)
            .where(Business.category_id == category_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Business)
            .where(Business.category_id == category_id)
            .order_by(desc(Business.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def search_businesses(
        self,
        query: str,
        skip: int,
        limit: int,
        filters: dict = None,
    ) -> tuple[list[Business], int]:
        search_filter = or_(
            Business.name.ilike(f"%{query}%"),
            Business.description.ilike(f"%{query}%"),
            Business.city.ilike(f"%{query}%"),
        )

        if filters:
            for key, value in filters.items():
                if hasattr(Business, key):
                    col = getattr(Business, key)
                    search_filter = and_(search_filter, col == value)

        base_filter = and_(
            search_filter,
            Business.status == BusinessStatus.ACTIVE,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Business)
            .where(base_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Business)
            .where(base_filter)
            .order_by(desc(Business.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_nearby_businesses(
        self,
        lat: float,
        lng: float,
        radius_km: float,
        skip: int,
        limit: int,
    ) -> tuple[list[Business], int]:
        lat_rad = func.radians(lat)
        lng_rad = func.radians(lng)
        col_lat = func.radians(Business.latitude)
        col_lng = func.radians(Business.longitude)

        haversine = func.acos(
            func.sin(lat_rad) * func.sin(col_lat)
            + func.cos(lat_rad) * func.cos(col_lat) * func.cos(col_lng - lng_rad)
        ) * 6371

        distance_filter = and_(
            haversine <= radius_km,
            Business.status == BusinessStatus.ACTIVE,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Business)
            .where(distance_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Business)
            .where(distance_filter)
            .order_by(haversine)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_featured_businesses(
        self, skip: int, limit: int
    ) -> tuple[list[Business], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Business)
            .where(
                Business.is_featured == True,
                Business.status == BusinessStatus.ACTIVE,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Business)
            .where(
                Business.is_featured == True,
                Business.status == BusinessStatus.ACTIVE,
            )
            .order_by(desc(Business.average_rating))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_top_rated_businesses(
        self, skip: int, limit: int
    ) -> tuple[list[Business], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Business)
            .where(
                Business.status == BusinessStatus.ACTIVE,
                Business.review_count > 0,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Business)
            .where(
                Business.status == BusinessStatus.ACTIVE,
                Business.review_count > 0,
            )
            .order_by(desc(Business.average_rating), desc(Business.review_count))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_verified_businesses(
        self, skip: int, limit: int
    ) -> tuple[list[Business], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Business)
            .where(
                Business.is_verified == True,
                Business.status == BusinessStatus.ACTIVE,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Business)
            .where(
                Business.is_verified == True,
                Business.status == BusinessStatus.ACTIVE,
            )
            .order_by(desc(Business.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def verify_business(self, business_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(Business).where(Business.id == business_id)
        )
        business = result.scalar_one_or_none()
        if not business:
            return False
        business.is_verified = True
        await self.db.flush()
        return True

    async def increment_view_count(self, business_id: uuid.UUID) -> None:
        await self.db.execute(
            update(Business)
            .where(Business.id == business_id)
            .values(view_count=Business.view_count + 1)
        )
        await self.db.flush()

    async def update_rating(self, business_id: uuid.UUID) -> None:
        from app.models.review import Review
        from app.models.enums import ReviewEntityType

        stats_result = await self.db.execute(
            select(
                func.avg(Review.rating).label('avg_rating'),
                func.count(Review.id).label('count'),
            )
            .where(
                Review.entity_type == ReviewEntityType.BUSINESS,
                Review.entity_id == business_id,
            )
        )
        row = stats_result.one_or_none()
        avg_rating = float(row.avg_rating) if row and row.avg_rating else 0.0
        review_count = row.count if row else 0

        await self.db.execute(
            update(Business)
            .where(Business.id == business_id)
            .values(
                average_rating=round(avg_rating, 2),
                review_count=review_count,
            )
        )
        await self.db.flush()

    async def get_business_promotions(
        self, business_id: uuid.UUID, active_only: bool = True
    ) -> list[Promotion]:
        filters = [Promotion.business_id == business_id]
        if active_only:
            filters.append(Promotion.is_active == True)

        result = await self.db.execute(
            select(Promotion)
            .where(and_(*filters))
            .order_by(desc(Promotion.created_at))
        )
        return list(result.scalars().all())

    async def create_promotion(self, **kwargs) -> Promotion:
        promotion = Promotion(**kwargs)
        self.db.add(promotion)
        await self.db.flush()
        await self.db.refresh(promotion)
        return promotion

    async def update_promotion(
        self, promotion_id: uuid.UUID, **kwargs
    ) -> Optional[Promotion]:
        result = await self.db.execute(
            select(Promotion).where(Promotion.id == promotion_id)
        )
        promotion = result.scalar_one_or_none()
        if not promotion:
            return None
        for key, value in kwargs.items():
            if hasattr(promotion, key):
                setattr(promotion, key, value)
        await self.db.flush()
        await self.db.refresh(promotion)
        return promotion

    async def delete_promotion(self, promotion_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(Promotion).where(Promotion.id == promotion_id)
        )
        promotion = result.scalar_one_or_none()
        if not promotion:
            return False
        await self.db.delete(promotion)
        await self.db.flush()
        return True

    async def increment_promotion_views(
        self, promotion_id: uuid.UUID
    ) -> None:
        await self.db.execute(
            update(Promotion)
            .where(Promotion.id == promotion_id)
            .values(view_count=Promotion.view_count + 1)
        )
        await self.db.flush()

    async def increment_promotion_clicks(
        self, promotion_id: uuid.UUID
    ) -> None:
        await self.db.execute(
            update(Promotion)
            .where(Promotion.id == promotion_id)
            .values(click_count=Promotion.click_count + 1)
        )
        await self.db.flush()
