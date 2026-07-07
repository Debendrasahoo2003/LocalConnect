from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.neighborhood_member import NeighborhoodMember
from app.repositories.base import BaseRepository


class NeighborhoodMemberRepository(BaseRepository):
    Model = NeighborhoodMember

    async def get_by_neighborhood_and_user(
        self, neighborhood_id: uuid.UUID, user_id: uuid.UUID
    ) -> Optional[NeighborhoodMember]:
        result = await self.db.execute(
            select(NeighborhoodMember).where(
                NeighborhoodMember.neighborhood_id == neighborhood_id,
                NeighborhoodMember.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()
