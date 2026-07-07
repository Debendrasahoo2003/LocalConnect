from __future__ import annotations

import math
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import BadRequestException, NotFoundException
from app.models.comment import Comment
from app.models.enums import (
    ModerationStatus,
    PostStatus,
    ReportEntityType,
    ReportStatus,
)
from app.models.event import Event
from app.models.post import Post
from app.models.report import Report
from app.repositories.business_repository import BusinessRepository
from app.repositories.comment_repository import CommentRepository
from app.repositories.event_repository import EventRepository
from app.repositories.post_repository import PostRepository
from app.repositories.report_repository import ReportRepository
from app.schemas.common import PaginatedResponse
from app.services.base import BaseService


class ModeratorService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.post_repo = self._get_repo(PostRepository)
        self.comment_repo = self._get_repo(CommentRepository)
        self.report_repo = self._get_repo(ReportRepository)
        self.business_repo = self._get_repo(BusinessRepository)
        self.event_repo = self._get_repo(EventRepository)

    async def get_pending_posts(self, page: int, page_size: int) -> PaginatedResponse:
        stmt = (
            select(Post)
            .where(Post.moderation_status == ModerationStatus.PENDING)
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Post.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Post.id)).where(
            Post.moderation_status == ModerationStatus.PENDING
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        from app.schemas.post import PostResponse
        return PaginatedResponse(
            items=[PostResponse.model_validate(p) for p in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def approve_post(self, post_id: UUID, moderator_id: UUID) -> None:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")

        post.moderation_status = ModerationStatus.APPROVED
        post.status = PostStatus.PUBLISHED
        await self.db.commit()

    async def reject_post(
        self, post_id: UUID, moderator_id: UUID, reason: str
    ) -> None:
        post = await self.post_repo.get_by_id(post_id)
        if not post:
            raise NotFoundException("Post not found")

        post.moderation_status = ModerationStatus.REJECTED
        post.moderation_note = reason
        post.status = PostStatus.ARCHIVED
        await self.db.commit()

    async def get_pending_reports(
        self, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(Report)
            .where(Report.status == ReportStatus.PENDING)
            .options(
                joinedload(Report.reporter),
                joinedload(Report.reviewed_by),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Report.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Report.id)).where(
            Report.status == ReportStatus.PENDING
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        from app.schemas.report import ReportResponse
        return PaginatedResponse(
            items=[ReportResponse.model_validate(r) for r in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def review_report(
        self,
        report_id: UUID,
        moderator_id: UUID,
        status: str,
        action_taken: Optional[str] = None,
    ) -> None:
        report = await self.report_repo.get_by_id(report_id)
        if not report:
            raise NotFoundException("Report not found")

        report_status = ReportStatus[status.upper()]
        report.status = report_status
        report.reviewed_by_id = moderator_id
        report.action_taken = action_taken
        await self.db.commit()

    async def suspend_user(
        self,
        user_id: UUID,
        moderator_id: UUID,
        reason: str,
        duration_hours: int = 24,
    ) -> None:
        from app.models.user import User
        user = await self.db.get(User, user_id)
        if not user:
            raise NotFoundException("User not found")

        from datetime import datetime, timedelta, timezone
        user.is_active = False
        await self.db.commit()

    async def get_pending_businesses(
        self, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(Business)
            .where(Business.status == "INACTIVE")
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Business.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Business.id)).where(
            Business.status == "INACTIVE"
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        from app.schemas.business import BusinessResponse
        return PaginatedResponse(
            items=[BusinessResponse.model_validate(b) for b in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def verify_business(
        self, business_id: UUID, moderator_id: UUID
    ) -> None:
        business = await self.business_repo.get_by_id(business_id)
        if not business:
            raise NotFoundException("Business not found")

        business.is_verified = True
        business.status = "ACTIVE"
        await self.db.commit()

    async def get_pending_events(
        self, page: int, page_size: int
    ) -> PaginatedResponse:
        from app.models.enums import ModerationStatus
        stmt = (
            select(Event)
            .where(Event.moderation_status == ModerationStatus.PENDING)
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Event.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Event.id)).where(
            Event.moderation_status == ModerationStatus.PENDING
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        from app.schemas.event import EventResponse
        return PaginatedResponse(
            items=[EventResponse.model_validate(e) for e in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def approve_event(self, event_id: UUID, moderator_id: UUID) -> None:
        from app.models.enums import ModerationStatus
        event = await self.event_repo.get_by_id(event_id)
        if not event:
            raise NotFoundException("Event not found")

        event.moderation_status = ModerationStatus.APPROVED
        await self.db.commit()


from app.models.business import Business
