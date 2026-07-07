from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.comment import Comment
from app.repositories.base import BaseRepository


class CommentRepository(BaseRepository):
    Model = Comment

    async def get_by_post(
        self, post_id: uuid.UUID, skip: int, limit: int, sort: str = "created_at"
    ) -> tuple[list[Comment], int]:
        sort_column = getattr(Comment, sort, Comment.created_at)

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Comment)
            .where(Comment.post_id == post_id, Comment.parent_id.is_(None))
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Comment)
            .where(Comment.post_id == post_id, Comment.parent_id.is_(None))
            .order_by(desc(sort_column))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_replies(
        self, parent_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Comment], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Comment)
            .where(Comment.parent_id == parent_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Comment)
            .where(Comment.parent_id == parent_id)
            .order_by(desc(Comment.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_by_author(
        self, author_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Comment], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Comment)
            .where(Comment.author_id == author_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Comment)
            .where(Comment.author_id == author_id)
            .order_by(desc(Comment.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_comment_count(self, post_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(Comment)
            .where(Comment.post_id == post_id)
        )
        return result.scalar_one()

    async def increment_reply_count(self, comment_id: uuid.UUID) -> None:
        await self.db.execute(
            update(Comment)
            .where(Comment.id == comment_id)
            .values(reply_count=Comment.reply_count + 1)
        )
        await self.db.flush()

    async def decrement_reply_count(self, comment_id: uuid.UUID) -> None:
        await self.db.execute(
            update(Comment)
            .where(Comment.id == comment_id)
            .values(reply_count=Comment.reply_count - 1)
        )
        await self.db.flush()
