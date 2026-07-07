from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import and_, desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.report import Report
from app.models.enums import ReportStatus
from app.repositories.base import BaseRepository


class ReportRepository(BaseRepository):
    Model = Report

    async def get_by_reporter(
        self, reporter_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Report], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Report)
            .where(Report.reporter_id == reporter_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Report)
            .where(Report.reporter_id == reporter_id)
            .order_by(desc(Report.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_by_entity(
        self, entity_type: str, entity_id: uuid.UUID
    ) -> list[Report]:
        result = await self.db.execute(
            select(Report).where(
                Report.entity_type == entity_type,
                Report.entity_id == entity_id,
            )
            .order_by(desc(Report.created_at))
        )
        return list(result.scalars().all())

    async def get_pending_reports(
        self, skip: int, limit: int
    ) -> tuple[list[Report], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Report)
            .where(Report.status == ReportStatus.PENDING)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Report)
            .where(Report.status == ReportStatus.PENDING)
            .order_by(desc(Report.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_reports_by_status(
        self, status: str, skip: int, limit: int
    ) -> tuple[list[Report], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Report)
            .where(Report.status == status)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Report)
            .where(Report.status == status)
            .order_by(desc(Report.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def review_report(
        self,
        report_id: uuid.UUID,
        reviewer_id: uuid.UUID,
        status: str,
        action_taken: str = None,
    ) -> Optional[Report]:
        result = await self.db.execute(
            select(Report).where(Report.id == report_id)
        )
        report = result.scalar_one_or_none()
        if not report:
            return None
        report.status = ReportStatus(status)
        report.reviewed_by_id = reviewer_id
        report.reviewed_at = datetime.utcnow()
        if action_taken is not None:
            report.action_taken = action_taken
        await self.db.flush()
        await self.db.refresh(report)
        return report
