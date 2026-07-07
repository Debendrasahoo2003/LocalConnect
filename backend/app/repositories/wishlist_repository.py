from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.wishlist import Wishlist
from app.repositories.base import BaseRepository


class WishlistRepository(BaseRepository):
    Model = Wishlist

    async def get_by_user_and_listing(
        self, user_id: uuid.UUID, listing_id: uuid.UUID
    ) -> Optional[Wishlist]:
        result = await self.db.execute(
            select(Wishlist).where(
                Wishlist.user_id == user_id,
                Wishlist.listing_id == listing_id,
            )
        )
        return result.scalar_one_or_none()
