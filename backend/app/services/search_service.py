from __future__ import annotations

import math
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func, or_, and_, desc, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.models.business import Business
from app.models.event import Event
from app.models.marketplace_listing import MarketplaceListing
from app.models.neighborhood import Neighborhood
from app.models.post import Post
from app.models.user import User
from app.schemas.business import BusinessListResponse, BusinessResponse
from app.schemas.common import PaginatedResponse
from app.schemas.event import EventListResponse, EventResponse
from app.schemas.marketplace import (
    MarketplaceListingListResponse,
    MarketplaceListingResponse,
)
from app.schemas.post import PostListResponse, PostResponse
from app.schemas.search import (
    AutocompleteResponse,
    SearchResultsResponse,
    SearchSuggestion,
)
from app.schemas.user import UserPublic
from app.services.base import BaseService


class SearchService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)

    async def global_search(
        self,
        query: str,
        entity_types: Optional[list[str]] = None,
        page: int = 1,
        page_size: int = 20,
        sort_by: str = "relevance",
        sort_order: str = "desc",
    ) -> SearchResultsResponse:
        results: dict[str, list[dict[str, Any]]] = {}
        counts: dict[str, int] = {}
        total_results = 0

        types_to_search = entity_types or ["users", "posts", "businesses", "events", "marketplace", "neighborhoods"]

        if "users" in types_to_search:
            users_result = await self.search_users(query, 1, 5)
            results["users"] = [
                u.model_dump() for u in users_result.items
            ]
            counts["users"] = users_result.total
            total_results += counts["users"]

        if "posts" in types_to_search:
            posts_result = await self.search_posts(query, 1, 5)
            results["posts"] = [
                p.model_dump() for p in posts_result.items
            ]
            counts["posts"] = posts_result.total
            total_results += counts["posts"]

        if "businesses" in types_to_search:
            biz_result = await self.search_businesses(query, 1, 5)
            results["businesses"] = [
                b.model_dump() for b in biz_result.items
            ]
            counts["businesses"] = biz_result.total
            total_results += counts["businesses"]

        if "events" in types_to_search:
            events_result = await self.search_events(query, 1, 5)
            results["events"] = [
                e.model_dump() for e in events_result.items
            ]
            counts["events"] = events_result.total
            total_results += counts["events"]

        if "marketplace" in types_to_search:
            marketplace_result = await self.search_marketplace(query, 1, 5)
            results["marketplace"] = [
                m.model_dump() for m in marketplace_result.items
            ]
            counts["marketplace"] = marketplace_result.total
            total_results += counts["marketplace"]

        if "neighborhoods" in types_to_search:
            hoods_result = await self.search_neighborhoods(query, 1, 5)
            results["neighborhoods"] = [
                h.model_dump() for h in hoods_result.items
            ]
            counts["neighborhoods"] = hoods_result.total
            total_results += counts["neighborhoods"]

        return SearchResultsResponse(
            query=query,
            results=results,
            counts=counts,
            total_results=total_results,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total_results / page_size)),
        )

    async def search_users(
        self, query: str, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(User)
            .where(
                and_(
                    User.is_active.is_(True),
                    or_(
                        User.username.ilike(f"%{query}%"),
                        User.full_name.ilike(f"%{query}%"),
                    ),
                )
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(User.username)
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = (
            select(func.count(User.id))
            .where(
                and_(
                    User.is_active.is_(True),
                    or_(
                        User.username.ilike(f"%{query}%"),
                        User.full_name.ilike(f"%{query}%"),
                    ),
                )
            )
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[UserPublic.model_validate(u) for u in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def search_posts(
        self,
        query: str,
        page: int,
        page_size: int,
        filters: Optional[dict] = None,
    ) -> PostListResponse:
        from app.models.enums import PostStatus
        conditions = [
            Post.status == PostStatus.PUBLISHED,
            Post.content.ilike(f"%{query}%"),
        ]

        if filters:
            if filters.get("hashtag"):
                conditions.append(Post.hashtags.contains([filters["hashtag"]]))

        stmt = (
            select(Post)
            .where(and_(*conditions))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Post.like_count))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Post.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PostListResponse(
            items=[PostResponse.model_validate(p) for p in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def search_marketplace(
        self,
        query: str,
        page: int,
        page_size: int,
        filters: Optional[dict] = None,
    ) -> MarketplaceListingListResponse:
        from app.models.enums import ListingStatus
        conditions = [
            MarketplaceListing.status == ListingStatus.ACTIVE,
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
            if filters.get("min_price"):
                from decimal import Decimal
                conditions.append(
                    MarketplaceListing.price >= Decimal(str(filters["min_price"]))
                )
            if filters.get("max_price"):
                from decimal import Decimal
                conditions.append(
                    MarketplaceListing.price <= Decimal(str(filters["max_price"]))
                )

        stmt = (
            select(MarketplaceListing)
            .where(and_(*conditions))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(MarketplaceListing.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(MarketplaceListing.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return MarketplaceListingListResponse(
            items=[MarketplaceListingResponse.model_validate(i) for i in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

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
            ),
        ]

        if filters:
            if filters.get("category_id"):
                conditions.append(Business.category_id == UUID(filters["category_id"]))
            if filters.get("city"):
                conditions.append(Business.city.ilike(f"%{filters['city']}%"))

        stmt = (
            select(Business)
            .where(and_(*conditions))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Business.average_rating))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Business.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return BusinessListResponse(
            items=[BusinessResponse.model_validate(b) for b in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def search_events(
        self,
        query: str,
        page: int,
        page_size: int,
        filters: Optional[dict] = None,
    ) -> EventListResponse:
        from app.models.enums import EventStatus
        conditions = [
            Event.status == EventStatus.PUBLISHED,
            or_(
                Event.title.ilike(f"%{query}%"),
                Event.description.ilike(f"%{query}%"),
            ),
        ]

        if filters:
            if filters.get("category"):
                conditions.append(Event.category == filters["category"])
            if filters.get("event_type"):
                conditions.append(Event.event_type == filters["event_type"])

        stmt = (
            select(Event)
            .where(and_(*conditions))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Event.start_date))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Event.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return EventListResponse(
            items=[EventResponse.model_validate(e) for e in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def search_neighborhoods(
        self, query: str, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(Neighborhood)
            .where(
                or_(
                    Neighborhood.name.ilike(f"%{query}%"),
                    Neighborhood.city.ilike(f"%{query}%"),
                    Neighborhood.state.ilike(f"%{query}%"),
                )
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Neighborhood.member_count))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Neighborhood.id)).where(
            or_(
                Neighborhood.name.ilike(f"%{query}%"),
                Neighborhood.city.ilike(f"%{query}%"),
                Neighborhood.state.ilike(f"%{query}%"),
            )
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_suggestions(
        self, query: str, limit: int = 5
    ) -> list[SearchSuggestion]:
        suggestions: list[SearchSuggestion] = []

        user_stmt = (
            select(User)
            .where(
                or_(
                    User.username.ilike(f"{query}%"),
                    User.full_name.ilike(f"{query}%"),
                )
            )
            .limit(limit)
        )
        user_result = await self.db.execute(user_stmt)
        for user in user_result.scalars().all():
            suggestions.append(
                SearchSuggestion(text=user.full_name, type="USERS", priority=1)
            )

        neighborhood_stmt = (
            select(Neighborhood)
            .where(Neighborhood.name.ilike(f"{query}%"))
            .limit(limit)
        )
        hood_result = await self.db.execute(neighborhood_stmt)
        for hood in hood_result.scalars().all():
            suggestions.append(
                SearchSuggestion(text=hood.name, type="NEIGHBORHOODS", priority=2)
            )

        return suggestions[:limit]

    async def autocomplete(
        self, query: str, limit: int = 5
    ) -> AutocompleteResponse:
        suggestions = await self.get_suggestions(query, limit)
        return AutocompleteResponse(suggestions=suggestions)

    async def get_trending_searches(self, limit: int = 10) -> list[str]:
        return []

    async def get_trending_hashtags(self, limit: int = 10) -> list[dict]:
        stmt = text("""
            SELECT hashtag, COUNT(*) as count
            FROM (
                SELECT jsonb_array_elements_text(hashtags) as hashtag
                FROM posts
                WHERE status = 'PUBLISHED'
                AND created_at >= NOW() - INTERVAL '7 days'
            ) t
            GROUP BY hashtag
            ORDER BY count DESC
            LIMIT :limit
        """)
        result = await self.db.execute(stmt, {"limit": limit})
        rows = result.all()
        return [{"hashtag": row.hashtag, "count": row.count} for row in rows]
