from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func, or_, and_, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import (
    BadRequestException,
    ForbiddenException,
    NotFoundException,
)
from app.models.bookmark import Bookmark
from app.models.enums import (
    BookmarkEntityType,
    ModerationStatus,
    PostStatus,
    ReportEntityType,
)
from app.models.post import Post
from app.models.post_image import PostImage
from app.models.reaction import Reaction
from app.repositories.post_repository import PostRepository
from app.repositories.bookmark_repository import BookmarkRepository
from app.repositories.report_repository import ReportRepository
from app.repositories.reaction_repository import ReactionRepository
from app.schemas.common import PaginatedResponse
from app.schemas.post import (
    PostCreate,
    PostListResponse,
    PostResponse,
    PostUpdate,
)
from app.services.base import BaseService


class PostService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.post_repo = self._get_repo(PostRepository)
        self.bookmark_repo = self._get_repo(BookmarkRepository)
        self.report_repo = self._get_repo(ReportRepository)
        self.reaction_repo = self._get_repo(ReactionRepository)

    async def create_post(
        self, data: PostCreate, author_id: UUID, images: Optional[list] = None
    ) -> Post:
        post = await self.post_repo.create(
            content=data.content,
            author_id=author_id,
            type=data.type.value,
            visibility=data.visibility.value,
            neighborhood_id=data.neighborhood_id,
            location_lat=data.location_lat,
            location_lng=data.location_lng,
            location_name=data.location_name,
            hashtags=data.hashtags or [],
            mentions=[str(m) for m in data.mentions] if data.mentions else [],
            tags=data.tags or [],
            is_pinned=data.is_pinned,
            scheduled_at=data.scheduled_at,
        )
        await self.commit_and_refresh(post)

        if images:
            for i, img_url in enumerate(images):
                post_image = PostImage(
                    post_id=post.id,
                    image_url=img_url,
                    thumbnail_url=img_url,
                    sort_order=i,
                )
                self.db.add(post_image)
            await self.db.commit()

        return post

    async def update_post(
        self, post_id: UUID, data: PostUpdate, user_id: UUID
    ) -> Post:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")
        if post.author_id != user_id:
            raise ForbiddenException("Not authorized to update this post")

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(post, key):
                setattr(post, key, value)

        post.edited_at = datetime.now(timezone.utc)
        await self.db.commit()
        await self.db.refresh(post)
        return post

    async def get_post(
        self, post_id: UUID, user_id: Optional[UUID] = None
    ) -> PostResponse:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")

        post.view_count += 1
        await self.db.commit()

        response = PostResponse.model_validate(post)

        if user_id:
            bookmark = await self.bookmark_repo.get_by_user_and_entity(
                user_id, BookmarkEntityType.POST, post_id
            )
            response.is_bookmarked = bookmark is not None

            reaction = await self.reaction_repo.get_user_reaction(
                user_id, "POST", post_id
            )
            response.user_reaction = reaction.reaction_type.value if reaction else None

        return response

    async def delete_post(self, post_id: UUID, user_id: UUID) -> None:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")
        if post.author_id != user_id:
            raise ForbiddenException("Not authorized to delete this post")

        post.status = PostStatus.DELETED
        await self.db.commit()

    async def get_feed(
        self,
        user_id: UUID,
        page: int,
        page_size: int,
        sort_by: str = "created_at",
        filters: Optional[dict] = None,
    ) -> PostListResponse:
        conditions = [Post.status == PostStatus.PUBLISHED]

        if filters:
            if filters.get("neighborhood_id"):
                conditions.append(
                    Post.neighborhood_id == UUID(filters["neighborhood_id"])
                )
            if filters.get("type"):
                conditions.append(Post.type == filters["type"])

        sort_col = getattr(Post, sort_by, Post.created_at)
        order_fn = desc if filters and filters.get("sort_order") == "asc" else desc

        stmt = (
            select(Post)
            .where(and_(*conditions))
            .options(joinedload(Post.author), joinedload(Post.images))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(order_fn(sort_col))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Post.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        post_responses = []
        for post in items:
            pr = PostResponse.model_validate(post)
            bookmark = await self.bookmark_repo.get_by_user_and_entity(
                user_id, BookmarkEntityType.POST, post.id
            )
            pr.is_bookmarked = bookmark is not None
            reaction = await self.reaction_repo.get_user_reaction(
                user_id, "POST", post.id
            )
            pr.user_reaction = reaction.reaction_type.value if reaction else None
            post_responses.append(pr)

        return PostListResponse(
            items=post_responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_trending(self, page: int, page_size: int) -> PostListResponse:
        stmt = (
            select(Post)
            .where(
                and_(
                    Post.status == PostStatus.PUBLISHED,
                    Post.is_trending.is_(True),
                )
            )
            .options(joinedload(Post.author), joinedload(Post.images))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Post.like_count + Post.comment_count + Post.share_count))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Post.id)).where(
            and_(
                Post.status == PostStatus.PUBLISHED,
                Post.is_trending.is_(True),
            )
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PostListResponse(
            items=[PostResponse.model_validate(p) for p in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_nearby_posts(
        self,
        lat: float,
        lng: float,
        radius_km: float,
        page: int,
        page_size: int,
    ) -> PostListResponse:
        lat_diff = radius_km / 111.0
        lng_diff = radius_km / (111.0 * abs(math.cos(math.radians(lat))) + 0.001)

        conditions = [
            Post.status == PostStatus.PUBLISHED,
            Post.location_lat.isnot(None),
            Post.location_lng.isnot(None),
            Post.location_lat >= lat - lat_diff,
            Post.location_lat <= lat + lat_diff,
            Post.location_lng >= lng - lng_diff,
            Post.location_lng <= lng + lng_diff,
        ]

        stmt = (
            select(Post)
            .where(and_(*conditions))
            .options(joinedload(Post.author), joinedload(Post.images))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Post.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Post.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PostListResponse(
            items=[PostResponse.model_validate(p) for p in items],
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
        conditions = [
            Post.status == PostStatus.PUBLISHED,
            Post.content.ilike(f"%{query}%"),
        ]

        if filters:
            if filters.get("neighborhood_id"):
                conditions.append(
                    Post.neighborhood_id == UUID(filters["neighborhood_id"])
                )
            if filters.get("type"):
                conditions.append(Post.type == filters["type"])

        stmt = (
            select(Post)
            .where(and_(*conditions))
            .options(joinedload(Post.author), joinedload(Post.images))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Post.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Post.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PostListResponse(
            items=[PostResponse.model_validate(p) for p in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_user_posts(
        self, user_id: UUID, page: int, page_size: int
    ) -> PostListResponse:
        stmt = (
            select(Post)
            .where(
                and_(
                    Post.author_id == user_id,
                    Post.status != PostStatus.DELETED,
                )
            )
            .options(joinedload(Post.author), joinedload(Post.images))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Post.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Post.id)).where(
            and_(
                Post.author_id == user_id,
                Post.status != PostStatus.DELETED,
            )
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PostListResponse(
            items=[PostResponse.model_validate(p) for p in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_pinned_posts(
        self, neighborhood_id: Optional[UUID] = None
    ) -> list:
        conditions = [Post.is_pinned.is_(True), Post.status == PostStatus.PUBLISHED]
        if neighborhood_id:
            conditions.append(Post.neighborhood_id == neighborhood_id)

        stmt = (
            select(Post)
            .where(and_(*conditions))
            .options(joinedload(Post.author), joinedload(Post.images))
            .order_by(desc(Post.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()
        return [PostResponse.model_validate(p) for p in items]

    async def pin_post(self, post_id: UUID, user_id: UUID) -> None:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")
        if post.author_id != user_id:
            raise ForbiddenException("Not authorized to pin this post")

        post.is_pinned = True
        await self.db.commit()

    async def unpin_post(self, post_id: UUID) -> None:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")

        post.is_pinned = False
        await self.db.commit()

    async def get_bookmarked_posts(
        self, user_id: UUID, page: int, page_size: int
    ) -> PostListResponse:
        stmt = (
            select(Post)
            .join(Bookmark, and_(
                Bookmark.entity_id == Post.id,
                Bookmark.entity_type == BookmarkEntityType.POST,
                Bookmark.user_id == user_id,
            ))
            .where(Post.status != PostStatus.DELETED)
            .options(joinedload(Post.author), joinedload(Post.images))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Bookmark.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = (
            select(func.count(Post.id))
            .join(Bookmark, and_(
                Bookmark.entity_id == Post.id,
                Bookmark.entity_type == BookmarkEntityType.POST,
                Bookmark.user_id == user_id,
            ))
            .where(Post.status != PostStatus.DELETED)
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PostListResponse(
            items=[PostResponse.model_validate(p) for p in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def bookmark_post(self, user_id: UUID, post_id: UUID) -> None:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")

        existing = await self.bookmark_repo.get_by_user_and_entity(
            user_id, BookmarkEntityType.POST, post_id
        )
        if existing:
            return

        bookmark = Bookmark(
            user_id=user_id,
            entity_type=BookmarkEntityType.POST,
            entity_id=post_id,
        )
        self.db.add(bookmark)
        await self.db.commit()

    async def unbookmark_post(self, user_id: UUID, post_id: UUID) -> None:
        bookmark = await self.bookmark_repo.get_by_user_and_entity(
            user_id, BookmarkEntityType.POST, post_id
        )
        if not bookmark:
            return

        await self.db.delete(bookmark)
        await self.db.commit()

    async def share_post(self, post_id: UUID, user_id: Optional[UUID] = None) -> None:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")

        post.share_count += 1
        await self.db.commit()

    async def report_post(
        self,
        post_id: UUID,
        reporter_id: UUID,
        reason: str,
        description: Optional[str] = None,
    ) -> None:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")

        await self.report_repo.create(
            reporter_id=reporter_id,
            entity_type=ReportEntityType.POST,
            entity_id=post_id,
            reason=reason,
            description=description,
        )
        await self.db.commit()

    async def get_drafts(
        self, user_id: UUID, page: int, page_size: int
    ) -> PostListResponse:
        stmt = (
            select(Post)
            .where(
                and_(
                    Post.author_id == user_id,
                    Post.status == PostStatus.DRAFT,
                )
            )
            .options(joinedload(Post.author), joinedload(Post.images))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Post.updated_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Post.id)).where(
            and_(
                Post.author_id == user_id,
                Post.status == PostStatus.DRAFT,
            )
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PostListResponse(
            items=[PostResponse.model_validate(p) for p in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def schedule_post(self, post_id: UUID, scheduled_at: datetime) -> None:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")

        post.scheduled_at = scheduled_at
        post.status = PostStatus.SCHEDULED
        await self.db.commit()

    async def get_by_hashtag(
        self, hashtag: str, page: int, page_size: int
    ) -> PostListResponse:
        stmt = (
            select(Post)
            .where(
                and_(
                    Post.status == PostStatus.PUBLISHED,
                    Post.hashtags.contains([hashtag]),
                )
            )
            .options(joinedload(Post.author), joinedload(Post.images))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Post.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Post.id)).where(
            and_(
                Post.status == PostStatus.PUBLISHED,
                Post.hashtags.contains([hashtag]),
            )
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PostListResponse(
            items=[PostResponse.model_validate(p) for p in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def moderate_post(
        self,
        post_id: UUID,
        status: str,
        moderator_id: UUID,
        note: Optional[str] = None,
    ) -> None:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")

        post.moderation_status = ModerationStatus[status.upper()]
        post.moderation_note = note
        if status.upper() == "REJECTED":
            post.status = PostStatus.ARCHIVED
        await self.db.commit()
