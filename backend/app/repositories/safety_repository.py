from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import and_, desc, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import AlertStatus, Severity
from app.models.safety_alert import SafetyAlert
from app.repositories.base import BaseRepository


class SafetyRepository(BaseRepository):
    Model = SafetyAlert

    async def get_by_reporter(
        self, reporter_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[SafetyAlert], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(SafetyAlert)
            .where(SafetyAlert.reporter_id == reporter_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(SafetyAlert)
            .where(SafetyAlert.reporter_id == reporter_id)
            .order_by(desc(SafetyAlert.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_by_neighborhood(
        self,
        neighborhood_id: uuid.UUID,
        skip: int,
        limit: int,
        alert_type: str = None,
    ) -> tuple[list[SafetyAlert], int]:
        filters = [SafetyAlert.neighborhood_id == neighborhood_id]
        if alert_type:
            filters.append(SafetyAlert.alert_type == alert_type)

        count_result = await self.db.execute(
            select(func.count())
            .select_from(SafetyAlert)
            .where(and_(*filters))
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(SafetyAlert)
            .where(and_(*filters))
            .order_by(desc(SafetyAlert.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_by_alert_type(
        self, alert_type: str, skip: int, limit: int
    ) -> tuple[list[SafetyAlert], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(SafetyAlert)
            .where(SafetyAlert.alert_type == alert_type)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(SafetyAlert)
            .where(SafetyAlert.alert_type == alert_type)
            .order_by(desc(SafetyAlert.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_nearby_alerts(
        self,
        lat: float,
        lng: float,
        radius_km: float,
        skip: int,
        limit: int,
        alert_type: str = None,
    ) -> tuple[list[SafetyAlert], int]:
        lat_rad = func.radians(lat)
        lng_rad = func.radians(lng)
        col_lat = func.radians(SafetyAlert.latitude)
        col_lng = func.radians(SafetyAlert.longitude)

        haversine = func.acos(
            func.sin(lat_rad) * func.sin(col_lat)
            + func.cos(lat_rad) * func.cos(col_lat) * func.cos(col_lng - lng_rad)
        ) * 6371

        filters = [haversine <= radius_km]
        if alert_type:
            filters.append(SafetyAlert.alert_type == alert_type)

        count_result = await self.db.execute(
            select(func.count())
            .select_from(SafetyAlert)
            .where(and_(*filters))
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(SafetyAlert)
            .where(and_(*filters))
            .order_by(desc(SafetyAlert.severity), desc(SafetyAlert.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_active_alerts(
        self, skip: int, limit: int
    ) -> tuple[list[SafetyAlert], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(SafetyAlert)
            .where(
                SafetyAlert.status.in_([AlertStatus.REPORTED, AlertStatus.VERIFIED])
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(SafetyAlert)
            .where(
                SafetyAlert.status.in_([AlertStatus.REPORTED, AlertStatus.VERIFIED])
            )
            .order_by(desc(SafetyAlert.severity), desc(SafetyAlert.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_high_severity_alerts(
        self, skip: int, limit: int
    ) -> tuple[list[SafetyAlert], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(SafetyAlert)
            .where(
                SafetyAlert.severity.in_([Severity.HIGH, Severity.CRITICAL]),
                SafetyAlert.status != AlertStatus.DISMISSED,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(SafetyAlert)
            .where(
                SafetyAlert.severity.in_([Severity.HIGH, Severity.CRITICAL]),
                SafetyAlert.status != AlertStatus.DISMISSED,
            )
            .order_by(desc(SafetyAlert.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def search_alerts(
        self, query: str, skip: int, limit: int
    ) -> tuple[list[SafetyAlert], int]:
        search_filter = or_(
            SafetyAlert.title.ilike(f"%{query}%"),
            SafetyAlert.description.ilike(f"%{query}%"),
            SafetyAlert.location_name.ilike(f"%{query}%"),
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(SafetyAlert)
            .where(search_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(SafetyAlert)
            .where(search_filter)
            .order_by(desc(SafetyAlert.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def update_status(
        self,
        alert_id: uuid.UUID,
        status: str,
        resolution_note: str = None,
        resolved_by: uuid.UUID = None,
    ) -> Optional[SafetyAlert]:
        result = await self.db.execute(
            select(SafetyAlert).where(SafetyAlert.id == alert_id)
        )
        alert = result.scalar_one_or_none()
        if not alert:
            return None
        alert.status = AlertStatus(status)
        if resolution_note is not None:
            alert.resolution_note = resolution_note
        if resolved_by is not None:
            pass
        if AlertStatus(status) in (AlertStatus.RESOLVED, AlertStatus.DISMISSED):
            alert.resolved_at = func.now()
        await self.db.flush()
        await self.db.refresh(alert)
        return alert

    async def increment_view_count(self, alert_id: uuid.UUID) -> None:
        await self.db.execute(
            update(SafetyAlert)
            .where(SafetyAlert.id == alert_id)
            .values(view_count=SafetyAlert.view_count + 1)
        )
        await self.db.flush()

    async def verify_alert(self, alert_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(SafetyAlert).where(SafetyAlert.id == alert_id)
        )
        alert = result.scalar_one_or_none()
        if not alert:
            return False
        alert.status = AlertStatus.VERIFIED
        await self.db.flush()
        return True
