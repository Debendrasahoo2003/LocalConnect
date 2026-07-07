from __future__ import annotations

import uuid
from datetime import datetime, timedelta
from typing import Optional

from sqlalchemy import and_, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog
from app.repositories.base import BaseRepository


class AuditLogRepository(BaseRepository):
    Model = AuditLog

    async def create_log(self, **kwargs) -> AuditLog:
        log = AuditLog(**kwargs)
        self.db.add(log)
        await self.db.flush()
        await self.db.refresh(log)
        return log

    async def get_logs(
        self, skip: int, limit: int, filters: dict = None
    ) -> tuple[list[AuditLog], int]:
        query = select(AuditLog)
        if filters:
            query = self._apply_filters(query, filters)

        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        result = await self.db.execute(
            query.order_by(desc(AuditLog.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_user_logs(
        self, user_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[AuditLog], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(AuditLog)
            .where(AuditLog.user_id == user_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(AuditLog)
            .where(AuditLog.user_id == user_id)
            .order_by(desc(AuditLog.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_logs_by_action(
        self, action: str, skip: int, limit: int
    ) -> tuple[list[AuditLog], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(AuditLog)
            .where(AuditLog.action == action)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(AuditLog)
            .where(AuditLog.action == action)
            .order_by(desc(AuditLog.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_logs_by_severity(
        self, severity: str, skip: int, limit: int
    ) -> tuple[list[AuditLog], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(AuditLog)
            .where(AuditLog.severity == severity)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(AuditLog)
            .where(AuditLog.severity == severity)
            .order_by(desc(AuditLog.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_logs_by_date_range(
        self,
        start: datetime,
        end: datetime,
        skip: int,
        limit: int,
    ) -> tuple[list[AuditLog], int]:
        date_filter = and_(
            AuditLog.created_at >= start,
            AuditLog.created_at <= end,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(AuditLog)
            .where(date_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(AuditLog)
            .where(date_filter)
            .order_by(desc(AuditLog.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def cleanup_old_logs(self, days: int = 90) -> int:
        cutoff = datetime.utcnow() - timedelta(days=days)
        from sqlalchemy import delete as sa_delete

        result = await self.db.execute(
            sa_delete(AuditLog).where(AuditLog.created_at < cutoff)
        )
        await self.db.flush()
        return result.rowcount
