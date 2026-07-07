from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func, or_, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import BadRequestException, ForbiddenException, NotFoundException
from app.models.enums import AlertStatus, Severity
from app.models.safety_alert import SafetyAlert
from app.repositories.safety_alert_repository import SafetyAlertRepository
from app.schemas.common import PaginatedResponse
from app.schemas.safety import (
    SafetyAlertCreate,
    SafetyAlertListResponse,
    SafetyAlertResponse,
    SafetyAlertUpdate,
)
from app.services.base import BaseService


class SafetyService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.alert_repo = self._get_repo(SafetyAlertRepository)

    async def create_alert(
        self, data: SafetyAlertCreate, reporter_id: UUID
    ) -> SafetyAlert:
        alert = await self.alert_repo.create(
            title=data.title,
            description=data.description,
            alert_type=data.alert_type.value,
            severity=data.severity.value,
            latitude=data.latitude,
            longitude=data.longitude,
            location_name=data.location_name,
            address=data.address,
            neighborhood_id=data.neighborhood_id,
            reporter_id=reporter_id,
            is_anonymous=data.is_anonymous,
            image_urls=data.image_urls or [],
        )
        await self.commit_and_refresh(alert)
        return alert

    async def update_alert(
        self, alert_id: UUID, data: SafetyAlertUpdate, user_id: UUID
    ) -> SafetyAlert:
        alert = await self.alert_repo.get_by_id(alert_id)
        if not alert:
            raise NotFoundException("Alert not found")
        if alert.reporter_id != user_id:
            raise ForbiddenException("Not authorized to update this alert")

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(alert, key):
                setattr(alert, key, value)

        await self.db.commit()
        await self.db.refresh(alert)
        return alert

    async def get_alert(self, alert_id: UUID) -> SafetyAlertResponse:
        alert = await self.alert_repo.get_by_id(alert_id)
        if not alert:
            raise NotFoundException("Alert not found")

        alert.view_count += 1
        await self.db.commit()

        return SafetyAlertResponse.model_validate(alert)

    async def get_nearby_alerts(
        self,
        lat: float,
        lng: float,
        radius_km: float,
        page: int,
        page_size: int,
        alert_type: Optional[str] = None,
    ) -> SafetyAlertListResponse:
        lat_diff = radius_km / 111.0
        lng_diff = radius_km / (111.0 * abs(math.cos(math.radians(lat))) + 0.001)

        conditions = [
            SafetyAlert.latitude >= lat - lat_diff,
            SafetyAlert.latitude <= lat + lat_diff,
            SafetyAlert.longitude >= lng - lng_diff,
            SafetyAlert.longitude <= lng + lng_diff,
        ]

        if alert_type:
            conditions.append(SafetyAlert.alert_type == alert_type.upper())

        stmt = (
            select(SafetyAlert)
            .where(and_(*conditions))
            .options(
                joinedload(SafetyAlert.reporter),
                joinedload(SafetyAlert.neighborhood),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(SafetyAlert.severity), desc(SafetyAlert.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(SafetyAlert.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return SafetyAlertListResponse(
            items=[SafetyAlertResponse.model_validate(a) for a in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_active_alerts(
        self, page: int, page_size: int
    ) -> SafetyAlertListResponse:
        conditions = [SafetyAlert.status.in_([AlertStatus.REPORTED, AlertStatus.VERIFIED])]

        stmt = (
            select(SafetyAlert)
            .where(and_(*conditions))
            .options(
                joinedload(SafetyAlert.reporter),
                joinedload(SafetyAlert.neighborhood),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(SafetyAlert.severity), desc(SafetyAlert.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(SafetyAlert.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return SafetyAlertListResponse(
            items=[SafetyAlertResponse.model_validate(a) for a in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_alerts_by_type(
        self, alert_type: str, page: int, page_size: int
    ) -> SafetyAlertListResponse:
        conditions = [SafetyAlert.alert_type == alert_type.upper()]

        stmt = (
            select(SafetyAlert)
            .where(and_(*conditions))
            .options(
                joinedload(SafetyAlert.reporter),
                joinedload(SafetyAlert.neighborhood),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(SafetyAlert.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(SafetyAlert.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return SafetyAlertListResponse(
            items=[SafetyAlertResponse.model_validate(a) for a in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def resolve_alert(
        self,
        alert_id: UUID,
        user_id: UUID,
        resolution_note: Optional[str] = None,
    ) -> None:
        alert = await self.alert_repo.get_by_id(alert_id)
        if not alert:
            raise NotFoundException("Alert not found")

        alert.status = AlertStatus.RESOLVED
        alert.resolution_note = resolution_note
        alert.resolved_at = datetime.now(timezone.utc)
        await self.db.commit()

    async def verify_alert(self, alert_id: UUID, moderator_id: UUID) -> None:
        alert = await self.alert_repo.get_by_id(alert_id)
        if not alert:
            raise NotFoundException("Alert not found")

        alert.status = AlertStatus.VERIFIED
        await self.db.commit()
