from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Any, Optional

from sqlalchemy import and_, desc, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import ModerationStatus, PostStatus, PostType
from app.models.post import Post
from app.repositories.base import BaseRepository


class PostRepository(BaseRepository):
    Model = Post

    async def get_by_author(
        self, author_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Post], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Post)
            .where(Post.author_id == author_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Post)
            .where(Post.author_id == author_id)
            .order_by(desc(Post.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_by_neighborhood(
        self,
        neighborhood_id: uuid.UUID,
        skip: int,
        limit: int,
        filters: dict = None,
    ) -> tuple[list[Post], int]:
        query = select(Post).where(Post.neighborhood_id == neighborhood_id)
        if filters:
            query = self._apply_filters(query, filters)

        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        query = query.order_by(desc(Post.created_at)).offset(skip).limit(limit)
        result = await self.db.execute(query)
        return list(result.scalars().all()), total

    async def get_feed_posts(
        self,
        user_id: uuid.UUID,
        neighborhood_ids: list[uuid.UUID],
        skip: int,
        limit: int,
        sort_by: str = "created_at",
    ) -> tuple[list[Post], int]:
        from app.models.follower import Follower

        following_subq = (
            select(Follower.following_id)
            .where(Follower.follower_id == user_id)
            .subquery()
        )

        feed_filter = or_(
            Post.neighborhood_id.in_(neighborhood_ids),
            Post.author_id.in_(select(following_subq.c.following_id)),
            Post.author_id == user_id,
        )

        query = select(Post).where(
            feed_filter,
            Post.status == PostStatus.PUBLISHED,
            Post.moderation_status == ModerationStatus.APPROVED,
        )

        count_result = await self.db.execute(
            select(func.count()).select_from(query.subquery())
        )
        total = count_result.scalar_one()

        sort_column = getattr(Post, sort_by, Post.created_at)
        query = (
            query.order_by(desc(sort_column))
            .offset(skip)
            .limit(limit)
        )
        result = await self.db.execute(query)
        return list(result.scalars().all()), total

    async def get_trending_posts(
        self, skip: int, limit: int
    ) -> tuple[list[Post], int]:
        recent = datetime.utcnow() - timedelta(days=7)

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Post)
            .where(
                Post.created_at >= recent,
                Post.status == PostStatus.PUBLISHED,
            )
        )
        total = count_result.scalar_one()

        trending_score = (
            Post.like_count * 2
            + Post.comment_count * 3
            + Post.share_count * 4
            + Post.view_count * 1
        )

        result = await self.db.execute(
            select(Post)
            .where(
                Post.created_at >= recent,
                Post.status == PostStatus.PUBLISHED,
            )
            .order_by(desc(trending_score))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_pinned_posts(
        self, neighborhood_id: uuid.UUID = None
    ) -> list[Post]:
        filters = [Post.is_pinned == True, Post.status == PostStatus.PUBLISHED]
        if neighborhood_id:
            filters.append(Post.neighborhood_id == neighborhood_id)

        result = await self.db.execute(
            select(Post)
            .where(and_(*filters))
            .order_by(desc(Post.created_at))
        )
        return list(result.scalars().all())

    async def get_nearby_posts(
        self,
        lat: float,
        lng: float,
        radius_km: float,
        skip: int,
        limit: int,
    ) -> tuple[list[Post], int]:
        lat_rad = func.radians(lat)
        lng_rad = func.radians(lng)
        col_lat = func.radians(Post.location_lat)
        col_lng = func.radians(Post.location_lng)

        haversine = func.acos(
            func.sin(lat_rad) * func.sin(col_lat)
            + func.cos(lat_rad) * func.cos(col_lat) * func.cos(col_lng - lng_rad)
        ) * 6371

        distance_filter = and_(
            Post.location_lat.isnot(None),
            Post.location_lng.isnot(None),
            haversine <= radius_km,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Post)
            .where(distance_filter, Post.status == PostStatus.PUBLISHED)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Post)
            .where(distance_filter, Post.status == PostStatus.PUBLISHED)
            .order_by(desc(Post.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def search_posts(
        self,
        query: str,
        skip: int,
        limit: int,
        filters: dict = None,
    ) -> tuple[list[Post], int]:
        search_filter = Post.content.ilike(f"%{query}%")

        if filters:
            for key, value in filters.items():
                if hasattr(Post, key):
                    col = getattr(Post, key)
                    search_filter = and_(search_filter, col == value)

        base_filter = and_(
            search_filter,
            Post.status == PostStatus.PUBLISHED,
        )

        count_result = await self.db.execute(
            select(func.count()).select_from(Post).where(base_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Post)
            .where(base_filter)
            .order_by(desc(Post.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_sponsored_posts(
        self, skip: int, limit: int
    ) -> tuple[list[Post], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Post)
            .where(
                Post.is_sponsored == True,
                Post.status == PostStatus.PUBLISHED,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Post)
            .where(
                Post.is_sponsored == True,
                Post.status == PostStatus.PUBLISHED,
            )
            .order_by(desc(Post.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_by_hashtag(
        self, hashtag: str, skip: int, limit: int
    ) -> tuple[list[Post], int]:
        hashtag_filter = Post.hashtags.contains([hashtag])

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Post)
            .where(hashtag_filter, Post.status == PostStatus.PUBLISHED)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Post)
            .where(hashtag_filter, Post.status == PostStatus.PUBLISHED)
            .order_by(desc(Post.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_recommended_posts(
        self, user_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Post], int]:
        from app.models.reaction import Reaction
        from app.models.follower import Follower

        liked_posts_subq = (
            select(Reaction.entity_id)
            .where(
                Reaction.user_id == user_id,
                Reaction.entity_type == "POST",
            )
            .subquery()
        )

        liked_authors_subq = (
            select(Post.author_id)
            .where(Post.id.in_(select(liked_posts_subq.c.entity_id)))
            .subquery()
        )

        following_subq = (
            select(Follower.following_id)
            .where(Follower.follower_id == user_id)
            .subquery()
        )

        similar_interests = select(liked_authors_subq.c.author_id).union(
            select(following_subq.c.following_id)
        ).subquery()

        recommended_filter = and_(
            Post.author_id.in_(select(similar_interests.c.author_id)),
            Post.status == PostStatus.PUBLISHED,
            Post.author_id != user_id,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Post)
            .where(recommended_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Post)
            .where(recommended_filter)
            .order_by(desc(Post.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def increment_view_count(self, post_id: uuid.UUID) -> None:
        await self.db.execute(
            update(Post)
            .where(Post.id == post_id)
            .values(view_count=Post.view_count + 1)
        )
        await self.db.flush()

    async def increment_share_count(self, post_id: uuid.UUID) -> None:
        await self.db.execute(
            update(Post)
            .where(Post.id == post_id)
            .values(share_count=Post.share_count + 1)
        )
        await self.db.flush()

    async def archive_post(self, post_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(Post).where(Post.id == post_id)
        )
        post = result.scalar_one_or_none()
        if not post:
            return False
        post.status = PostStatus.ARCHIVED
        await self.db.flush()
        return True

    async def get_edit_history(self, post_id: uuid.UUID) -> list[dict]:
        result = await self.db.execute(
            select(Post).where(Post.id == post_id)
        )
        post = result.scalar_one_or_none()
        if not post or not post.edit_history:
            return []
        return list(post.edit_history)

    async def get_posts_by_type(
        self, post_type: PostType, skip: int, limit: int
    ) -> tuple[list[Post], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Post)
            .where(
                Post.type == post_type,
                Post.status == PostStatus.PUBLISHED,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Post)
            .where(
                Post.type == post_type,
                Post.status == PostStatus.PUBLISHED,
            )
            .order_by(desc(Post.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_drafts(
        self, author_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Post], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Post)
            .where(
                Post.author_id == author_id,
                Post.status == PostStatus.DRAFT,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Post)
            .where(
                Post.author_id == author_id,
                Post.status == PostStatus.DRAFT,
            )
            .order_by(desc(Post.updated_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_scheduled_posts(
        self, skip: int, limit: int
    ) -> list[Post]:
        now = datetime.utcnow()
        result = await self.db.execute(
            select(Post)
            .where(
                Post.status == PostStatus.SCHEDULED,
                Post.scheduled_at <= now,
            )
            .order_by(Post.scheduled_at)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_pending_moderation(
        self, skip: int, limit: int
    ) -> tuple[list[Post], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Post)
            .where(Post.moderation_status == ModerationStatus.PENDING)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Post)
            .where(Post.moderation_status == ModerationStatus.PENDING)
            .order_by(desc(Post.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def moderate_post(
        self,
        post_id: uuid.UUID,
        status: str,
        note: str = None,
    ) -> Optional[Post]:
        result = await self.db.execute(
            select(Post).where(Post.id == post_id)
        )
        post = result.scalar_one_or_none()
        if not post:
            return None
        post.moderation_status = ModerationStatus(status)
        if note is not None:
            post.moderation_note = note
        await self.db.flush()
        await self.db.refresh(post)
        return post
