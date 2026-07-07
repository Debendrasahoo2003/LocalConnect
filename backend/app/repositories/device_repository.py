from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.device import Device
from app.repositories.base import BaseRepository


class DeviceRepository(BaseRepository):
    Model = Device

    async def register_device(self, user_id: uuid.UUID, **kwargs) -> Device:
        device = Device(user_id=user_id, **kwargs)
        self.db.add(device)
        await self.db.flush()
        await self.db.refresh(device)
        return device

    async def update_device(
        self, device_id: uuid.UUID, **kwargs
    ) -> Optional[Device]:
        result = await self.db.execute(
            select(Device).where(Device.id == device_id)
        )
        device = result.scalar_one_or_none()
        if not device:
            return None
        for key, value in kwargs.items():
            if hasattr(device, key):
                setattr(device, key, value)
        await self.db.flush()
        await self.db.refresh(device)
        return device

    async def remove_device(self, device_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(Device).where(Device.id == device_id)
        )
        device = result.scalar_one_or_none()
        if not device:
            return False
        await self.db.delete(device)
        await self.db.flush()
        return True

    async def get_user_devices(self, user_id: uuid.UUID) -> list[Device]:
        result = await self.db.execute(
            select(Device)
            .where(Device.user_id == user_id)
            .order_by(Device.last_used_at.desc())
        )
        return list(result.scalars().all())

    async def get_device_by_token(
        self, device_token: str
    ) -> Optional[Device]:
        result = await self.db.execute(
            select(Device).where(Device.device_token == device_token)
        )
        return result.scalar_one_or_none()

    async def get_active_devices(
        self, user_id: uuid.UUID
    ) -> list[Device]:
        result = await self.db.execute(
            select(Device)
            .where(
                Device.user_id == user_id,
                Device.is_active == True,
            )
            .order_by(Device.last_used_at.desc())
        )
        return list(result.scalars().all())
