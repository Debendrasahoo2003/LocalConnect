from __future__ import annotations

import math
from typing import Optional
from uuid import UUID

from sqlalchemy import select, func, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import BadRequestException, ForbiddenException, NotFoundException
from app.models.comment import Comment
from app.models.enums import ModerationStatus, ReportEntityType
from app.repositories.comment_repository import CommentRepository
from app.repositories.report_repository import ReportRepository
from app.schemas.comment import (
    CommentCreate,
    CommentListResponse,
    CommentResponse,
    CommentUpdate,
)
from app.services.base import BaseService


class CommentService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.comment_repo = self._get_repo(CommentRepository)
        self.report_repo = self._get_repo(ReportRepository)

    async def create_comment(self, data: CommentCreate, author_id: UUID) -> Comment:
        if data.parent_id:
            parent = await self.comment_repo.get_by_id(data.parent_id)
            if not parent:
                raise NotFoundException("Parent comment not found")

        comment = await self.comment_repo.create(
            content=data.content,
            author_id=author_id,
            post_id=data.post_id,
            parent_id=data.parent_id,
        )
        await self.commit_and_refresh(comment)

        if data.parent_id:
            parent = await self.comment_repo.get_by_id(data.parent_id)
            if parent:
                parent.reply_count += 1
                await self.db.commit()

        from app.models.post import Post
        post = await self.db.get(Post, data.post_id)
        if post:
            post.comment_count += 1
            await self.db.commit()

        return comment

    async def update_comment(
        self, comment_id: UUID, data: CommentUpdate, user_id: UUID
    ) -> Comment:
        comment = await self.comment_repo.get_by_id(comment_id)
        if not comment:
            raise NotFoundException("Comment not found")
        if comment.author_id != user_id:
            raise ForbiddenException("Not authorized to update this comment")

        comment.content = data.content
        comment.edited_at = None
        await self.db.commit()
        await self.db.refresh(comment)
        return comment

    async def delete_comment(self, comment_id: UUID, user_id: UUID) -> None:
        comment = await self.comment_repo.get_by_id(comment_id)
        if not comment:
            raise NotFoundException("Comment not found")
        if comment.author_id != user_id:
            raise ForbiddenException("Not authorized to delete this comment")

        comment.is_deleted = True
        await self.db.commit()

    async def get_post_comments(
        self,
        post_id: UUID,
        page: int,
        page_size: int,
        sort: str = "created_at",
    ) -> CommentListResponse:
        conditions = [
            Comment.post_id == post_id,
            Comment.parent_id.is_(None),
            Comment.is_deleted.is_(False),
        ]

        sort_col = getattr(Comment, sort, Comment.created_at)
        order_fn = desc

        stmt = (
            select(Comment)
            .where(and_(*conditions))
            .options(joinedload(Comment.author))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(order_fn(sort_col))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Comment.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return CommentListResponse(
            items=[CommentResponse.model_validate(c) for c in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_replies(
        self, comment_id: UUID, page: int, page_size: int
    ) -> CommentListResponse:
        conditions = [
            Comment.parent_id == comment_id,
            Comment.is_deleted.is_(False),
        ]

        stmt = (
            select(Comment)
            .where(and_(*conditions))
            .options(joinedload(Comment.author))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Comment.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Comment.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return CommentListResponse(
            items=[CommentResponse.model_validate(c) for c in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def report_comment(
        self,
        comment_id: UUID,
        reporter_id: UUID,
        reason: str,
    ) -> None:
        comment = await self.comment_repo.get_by_id(comment_id)
        if not comment:
            raise NotFoundException("Comment not found")

        await self.report_repo.create(
            reporter_id=reporter_id,
            entity_type=ReportEntityType.COMMENT,
            entity_id=comment_id,
            reason=reason,
        )
        await self.db.commit()
