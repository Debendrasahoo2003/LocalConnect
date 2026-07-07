from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import select, func, text, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.services.base import BaseService


class AnalyticsService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)

    async def get_dau(self, period: str = "7d") -> list[dict]:
        days = int(period.replace("d", ""))
        stmt = text("""
            SELECT
                DATE(last_login) as date,
                COUNT(DISTINCT id) as count
            FROM users
            WHERE last_login >= NOW() - :period::interval
            GROUP BY DATE(last_login)
            ORDER BY date
        """)
        result = await self.db.execute(stmt, {"period": f"{days} days"})
        return [
            {"date": str(row.date), "count": row.count}
            for row in result.all()
        ]

    async def get_mau(self, period: str = "6m") -> list[dict]:
        stmt = text("""
            SELECT
                DATE_TRUNC('month', last_login) as month,
                COUNT(DISTINCT id) as count
            FROM users
            WHERE last_login >= NOW() - :period::interval
            GROUP BY DATE_TRUNC('month', last_login)
            ORDER BY month
        """)
        result = await self.db.execute(stmt, {"period": period})
        return [
            {"month": str(row.month), "count": row.count}
            for row in result.all()
        ]

    async def get_engagement_metrics(self, period: str = "30d") -> dict:
        days = int(period.replace("d", ""))
        stmt = text("""
            SELECT
                DATE(created_at) as date,
                COUNT(*) FILTER (WHERE table_name = 'posts') as posts,
                COUNT(*) FILTER (WHERE table_name = 'comments') as comments
            FROM (
                SELECT created_at, 'posts' as table_name FROM posts
                WHERE created_at >= NOW() - :period::interval
                UNION ALL
                SELECT created_at, 'comments' as table_name FROM comments
                WHERE created_at >= NOW() - :period::interval
            ) t
            GROUP BY DATE(created_at)
            ORDER BY date
        """)
        result = await self.db.execute(stmt, {"period": f"{days} days"})
        rows = result.all()

        total_posts = sum(row.posts for row in rows)
        total_comments = sum(row.comments for row in rows)

        return {
            "total_posts": total_posts,
            "total_comments": total_comments,
            "daily_data": [
                {
                    "date": str(row.date),
                    "posts": row.posts,
                    "comments": row.comments,
                }
                for row in rows
            ],
        }

    async def get_marketplace_analytics(self, period: str = "30d") -> dict:
        days = int(period.replace("d", ""))
        stmt = text("""
            SELECT
                COUNT(*) as total_listings,
                COUNT(*) FILTER (WHERE status = 'SOLD') as total_sold,
                COALESCE(SUM(price) FILTER (WHERE status = 'SOLD'), 0) as revenue
            FROM marketplace_listings
            WHERE created_at >= NOW() - :period::interval
        """)
        result = await self.db.execute(stmt, {"period": f"{days} days"})
        row = result.one()
        return {
            "total_listings": row.total_listings,
            "total_sold": row.total_sold,
            "revenue": float(row.revenue),
        }

    async def get_business_analytics(self, period: str = "30d") -> dict:
        days = int(period.replace("d", ""))
        stmt = text("""
            SELECT
                COUNT(*) as total_businesses,
                COUNT(*) FILTER (WHERE is_verified) as verified_count,
                AVG(average_rating) as avg_rating
            FROM businesses
            WHERE created_at >= NOW() - :period::interval
        """)
        result = await self.db.execute(stmt, {"period": f"{days} days"})
        row = result.one()
        return {
            "total_businesses": row.total_businesses,
            "verified_count": row.verified_count,
            "average_rating": float(row.avg_rating) if row.avg_rating else 0.0,
        }

    async def get_growth_metrics(self, period: str = "30d") -> dict:
        days = int(period.replace("d", ""))
        now = datetime.now(timezone.utc)
        since = now - timedelta(days=days)

        total_users = await self._count(User)
        new_users = await self._count(User, User.created_at >= since)

        stmt = text("""
            SELECT
                DATE(created_at) as date,
                COUNT(*) as count
            FROM users
            WHERE created_at >= NOW() - :period::interval
            GROUP BY DATE(created_at)
            ORDER BY date
        """)
        result = await self.db.execute(stmt, {"period": f"{days} days"})
        growth_data = [
            {"date": str(row.date), "new_users": row.count}
            for row in result.all()
        ]

        return {
            "total_users": total_users,
            "new_users": new_users,
            "retention_rate": 0.0,
            "growth_data": growth_data,
        }

    async def get_popular_neighborhoods(self, limit: int = 10) -> list:
        from app.models.neighborhood import Neighborhood
        stmt = (
            select(Neighborhood)
            .order_by(Neighborhood.member_count.desc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        neighborhoods = result.scalars().all()
        from app.schemas.neighborhood import NeighborhoodResponse
        return [NeighborhoodResponse.model_validate(n) for n in neighborhoods]

    async def get_revenue_analytics(self, period: str = "30d") -> dict:
        days = int(period.replace("d", ""))
        return {
            "total_revenue": 0.0,
            "revenue_by_period": [],
            "average_order_value": 0.0,
            "conversion_rate": 0.0,
        }

    async def _count(self, model: Any, *filters: Any) -> int:
        stmt = select(func.count(model.id))
        if filters:
            stmt = stmt.where(and_(*filters))
        result = await self.db.execute(stmt)
        return result.scalar() or 0
