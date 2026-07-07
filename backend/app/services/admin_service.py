from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func, or_, and_, desc, text
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import BadRequestException, NotFoundException
from app.models.audit_log import AuditLog
from app.models.enums import (
    AuditAction,
    AuditSeverity,
    ReportStatus,
    UserRole,
)
from app.models.report import Report
from app.models.user import User
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.report_repository import ReportRepository
from app.repositories.user_repository import UserRepository
from app.schemas.admin import (
    AdminAction,
    DashboardStatsResponse,
    PlatformAnalyticsResponse,
    UserManagementResponse,
    AuditLogResponse,
    AuditLogListResponse,
)
from app.schemas.common import PaginatedResponse
from app.services.base import BaseService


class AdminService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.user_repo = self._get_repo(UserRepository)
        self.report_repo = self._get_repo(ReportRepository)
        self.audit_repo = self._get_repo(AuditLogRepository)

    async def get_dashboard_stats(self) -> DashboardStatsResponse:
        now = datetime.now(timezone.utc)
        today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
        last_7d = today_start - timedelta(days=7)
        last_30d = today_start - timedelta(days=30)

        total_users = await self._count(User)
        total_posts = await self._count_model("posts")
        total_comments = await self._count_model("comments")
        total_businesses = await self._count_model("businesses")
        total_marketplace = await self._count_model("marketplace_listings")
        total_events = await self._count_model("events")
        total_reports = await self._count(Report)

        dau = await self._count(User, User.last_login >= today_start)
        mau = await self._count(User, User.last_login >= last_30d)

        users_7d_ago = await self._count(User, User.created_at >= last_7d)
        users_30d_ago = await self._count(User, User.created_at >= last_30d)

        return DashboardStatsResponse(
            dau=dau,
            mau=mau,
            total_users=total_users,
            total_posts=total_posts,
            total_comments=total_comments,
            total_businesses=total_businesses,
            total_marketplace=total_marketplace,
            total_events=total_events,
            total_reports=total_reports,
            revenue=0.0,
            growth_percentages={
                "users_7d": float(users_7d_ago),
                "users_30d": float(users_30d_ago),
            },
        )

    async def get_users(
        self,
        page: int,
        page_size: int,
        filters: Optional[dict] = None,
    ) -> PaginatedResponse:
        conditions = []
        if filters:
            if filters.get("is_active") is not None:
                conditions.append(User.is_active == filters["is_active"])
            if filters.get("role"):
                conditions.append(User.role == UserRole[filters["role"].upper()])
            if filters.get("search"):
                conditions.append(
                    or_(
                        User.username.ilike(f"%{filters['search']}%"),
                        User.email.ilike(f"%{filters['search']}%"),
                        User.full_name.ilike(f"%{filters['search']}%"),
                    )
                )

        stmt = (
            select(User)
            .where(and_(*conditions) if conditions else True)
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(User.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(User.id)).where(
            and_(*conditions) if conditions else True
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[UserManagementResponse.model_validate(u) for u in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_user_details(self, user_id: UUID) -> UserManagementResponse:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")
        return UserManagementResponse.model_validate(user)

    async def suspend_user(
        self, user_id: UUID, admin_id: UUID, reason: str
    ) -> None:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        user.is_active = False
        await self.db.commit()

        await self._log_audit(
            actor_id=admin_id,
            action=AuditAction.SUSPEND,
            entity_type="user",
            entity_id=user_id,
            description=reason,
        )

    async def activate_user(self, user_id: UUID, admin_id: UUID) -> None:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        user.is_active = True
        await self.db.commit()

        await self._log_audit(
            actor_id=admin_id,
            action=AuditAction.UPDATE,
            entity_type="user",
            entity_id=user_id,
            description="User activated",
        )

    async def delete_user(self, user_id: UUID, admin_id: UUID) -> None:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        user.is_active = False
        user.email = f"deleted_{user.id}@localconnect.app"
        user.username = f"deleted_{user.id}"
        await self.db.commit()

        await self._log_audit(
            actor_id=admin_id,
            action=AuditAction.DELETE,
            entity_type="user",
            entity_id=user_id,
            description="User deleted",
        )

    async def get_reports(
        self,
        page: int,
        page_size: int,
        status: Optional[str] = None,
    ) -> PaginatedResponse:
        conditions = []
        if status:
            conditions.append(Report.status == ReportStatus[status.upper()])

        stmt = (
            select(Report)
            .where(and_(*conditions) if conditions else True)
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
            and_(*conditions) if conditions else True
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

    async def get_audit_logs(
        self,
        page: int,
        page_size: int,
        filters: Optional[dict] = None,
    ) -> PaginatedResponse:
        conditions = []
        if filters:
            if filters.get("action"):
                conditions.append(AuditLog.action == AuditAction[filters["action"].upper()])
            if filters.get("user_id"):
                conditions.append(
                    AuditLog.user_id == UUID(filters["user_id"])
                )
            if filters.get("entity_type"):
                conditions.append(AuditLog.entity_type == filters["entity_type"])

        stmt = (
            select(AuditLog)
            .where(and_(*conditions) if conditions else True)
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(AuditLog.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(AuditLog.id)).where(
            and_(*conditions) if conditions else True
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[AuditLogResponse.model_validate(a) for a in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_platform_analytics(self, period: str = "30d") -> PlatformAnalyticsResponse:
        days = int(period.replace("d", ""))
        now = datetime.now(timezone.utc)
        since = now - timedelta(days=days)

        total_users = await self._count(User)
        total_posts = await self._count_model("posts")
        total_comments = await self._count_model("comments")
        total_businesses = await self._count_model("businesses")
        total_marketplace = await self._count_model("marketplace_listings")
        total_events = await self._count_model("events")
        dau = await self._count(User, User.last_login >= now.replace(hour=0, minute=0, second=0, microsecond=0))
        mau = await self._count(User, User.last_login >= now - timedelta(days=30))
        new_users_today = await self._count(User, User.created_at >= now.replace(hour=0, minute=0, second=0, microsecond=0))
        new_posts_today = await self._count_model("posts", f"created_at >= '{now.replace(hour=0, minute=0, second=0, microsecond=0).isoformat()}'")
        active_neighborhoods = await self._count_model("neighborhoods")

        return PlatformAnalyticsResponse(
            total_users=total_users,
            total_posts=total_posts,
            total_comments=total_comments,
            total_businesses=total_businesses,
            total_marketplace_listings=total_marketplace,
            total_events=total_events,
            dau=dau,
            mau=mau,
            new_users_today=new_users_today,
            new_posts_today=new_posts_today,
            active_neighborhoods=active_neighborhoods,
            user_growth=[],
            post_growth=[],
            engagement_metrics={},
            retention_rate=0.0,
            top_neighborhoods=[],
            top_categories=[],
        )

    async def get_moderation_queue(
        self, page: int, page_size: int
    ) -> dict:
        from app.models.enums import ModerationStatus
        from app.models.post import Post
        from app.models.comment import Comment

        pending_posts_stmt = (
            select(Post)
            .where(Post.moderation_status == ModerationStatus.PENDING)
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Post.created_at))
        )
        posts_result = await self.db.execute(pending_posts_stmt)
        pending_posts = posts_result.scalars().all()

        pending_comments_stmt = (
            select(Comment)
            .where(Comment.moderation_status == ModerationStatus.PENDING)
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Comment.created_at))
        )
        comments_result = await self.db.execute(pending_comments_stmt)
        pending_comments = comments_result.scalars().all()

        return {
            "pending_posts": [{"id": str(p.id), "content": p.content[:200], "author_id": str(p.author_id), "created_at": p.created_at.isoformat()} for p in pending_posts],
            "pending_comments": [{"id": str(c.id), "content": c.content[:200], "author_id": str(c.author_id), "created_at": c.created_at.isoformat()} for c in pending_comments],
            "page": page,
            "page_size": page_size,
        }

    async def manage_role(
        self, user_id: UUID, role: str, admin_id: UUID
    ) -> None:
        user = await self.user_repo.get_by_id(user_id)
        if not user:
            raise NotFoundException("User not found")

        user.role = UserRole[role.upper()]
        await self.db.commit()

        await self._log_audit(
            actor_id=admin_id,
            action=AuditAction.UPDATE,
            entity_type="user",
            entity_id=user_id,
            description=f"Role changed to {role}",
        )

    async def get_system_logs(
        self,
        page: int,
        page_size: int,
        severity: Optional[str] = None,
    ) -> PaginatedResponse:
        conditions = []
        if severity:
            conditions.append(
                AuditLog.severity == AuditSeverity[severity.upper()]
            )

        stmt = (
            select(AuditLog)
            .where(and_(*conditions) if conditions else True)
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(AuditLog.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(AuditLog.id)).where(
            and_(*conditions) if conditions else True
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        from app.schemas.admin import SystemLogResponse
        return PaginatedResponse(
            items=[SystemLogResponse.model_validate(a) for a in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def _count(self, model: Any, *filters: Any) -> int:
        stmt = select(func.count(model.id))
        if filters:
            stmt = stmt.where(and_(*filters))
        result = await self.db.execute(stmt)
        return result.scalar() or 0

    async def _count_model(self, table_name: str, where_clause: str = "") -> int:
        query = f"SELECT COUNT(*) FROM {table_name}"
        if where_clause:
            query += f" WHERE {where_clause}"
        result = await self.db.execute(text(query))
        return result.scalar() or 0

    async def _log_audit(
        self,
        actor_id: UUID,
        action: AuditAction,
        entity_type: str,
        entity_id: UUID,
        description: str,
    ) -> None:
        log = AuditLog(
            user_id=actor_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            description=description,
            severity=AuditSeverity.INFO,
        )
        self.db.add(log)
        await self.db.commit()
