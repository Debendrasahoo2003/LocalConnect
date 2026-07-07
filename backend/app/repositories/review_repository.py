from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import and_, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import ModerationStatus
from app.models.review import Review
from app.repositories.base import BaseRepository


class ReviewRepository(BaseRepository):
    Model = Review

    async def get_by_entity(
        self,
        entity_type: str,
        entity_id: uuid.UUID,
        skip: int,
        limit: int,
    ) -> tuple[list[Review], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Review)
            .where(
                Review.entity_type == entity_type,
                Review.entity_id == entity_id,
                Review.moderation_status == ModerationStatus.APPROVED,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Review)
            .where(
                Review.entity_type == entity_type,
                Review.entity_id == entity_id,
                Review.moderation_status == ModerationStatus.APPROVED,
            )
            .order_by(desc(Review.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_by_reviewer(
        self, reviewer_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Review], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Review)
            .where(Review.reviewer_id == reviewer_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Review)
            .where(Review.reviewer_id == reviewer_id)
            .order_by(desc(Review.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_rating_stats(
        self, entity_type: str, entity_id: uuid.UUID
    ) -> dict:
        from sqlalchemy import case

        stats_result = await self.db.execute(
            select(
                func.avg(Review.rating).label('average'),
                func.count(Review.id).label('count'),
                func.sum(
                    case((Review.rating == 1, 1), else_=0)
                ).label('1'),
                func.sum(
                    case((Review.rating == 2, 1), else_=0)
                ).label('2'),
                func.sum(
                    case((Review.rating == 3, 1), else_=0)
                ).label('3'),
                func.sum(
                    case((Review.rating == 4, 1), else_=0)
                ).label('4'),
                func.sum(
                    case((Review.rating == 5, 1), else_=0)
                ).label('5'),
            )
            .where(
                Review.entity_type == entity_type,
                Review.entity_id == entity_id,
                Review.moderation_status == ModerationStatus.APPROVED,
            )
        )
        row = stats_result.one_or_none()
        if not row or not row.count:
            return {
                "average": 0.0,
                "count": 0,
                "distribution": {1: 0, 2: 0, 3: 0, 4: 0, 5: 0},
            }

        return {
            "average": round(float(row.average), 2) if row.average else 0.0,
            "count": row.count,
            "distribution": {
                1: row[2] or 0,
                2: row[3] or 0,
                3: row[4] or 0,
                4: row[5] or 0,
                5: row[6] or 0,
            },
        }

    async def has_reviewed(
        self, reviewer_id: uuid.UUID, entity_type: str, entity_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(
                select(Review)
                .where(
                    Review.reviewer_id == reviewer_id,
                    Review.entity_type == entity_type,
                    Review.entity_id == entity_id,
                )
                .exists()
            )
        )
        return result.scalar_one()

    async def moderate_review(
        self, review_id: uuid.UUID, status: str
    ) -> Optional[Review]:
        result = await self.db.execute(
            select(Review).where(Review.id == review_id)
        )
        review = result.scalar_one_or_none()
        if not review:
            return None
        review.moderation_status = ModerationStatus(status)
        await self.db.flush()
        await self.db.refresh(review)
        return review
