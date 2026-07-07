from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.invitation import Invitation
from app.repositories.base import BaseRepository


class InvitationRepository(BaseRepository):
    Model = Invitation

    async def get_by_token(self, token: str) -> Optional[Invitation]:
        result = await self.db.execute(
            select(Invitation).where(Invitation.token == token)
        )
        return result.scalar_one_or_none()

    async def get_pending_by_email(
        self, neighborhood_id: uuid.UUID, email: str
    ) -> Optional[Invitation]:
        from app.models.enums import InvitationStatus

        result = await self.db.execute(
            select(Invitation).where(
                Invitation.neighborhood_id == neighborhood_id,
                Invitation.email == email,
                Invitation.status == InvitationStatus.PENDING,
            )
        )
        return result.scalar_one_or_none()
