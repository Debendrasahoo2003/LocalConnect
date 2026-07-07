from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import and_, desc, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.bookmark import Bookmark
from app.repositories.base import BaseRepository


class BookmarkRepository(BaseRepository):
    Model = Bookmark

    async def get_user_bookmarks(
        self,
        user_id: uuid.UUID,
        entity_type: str = None,
        collection: str = None,
        skip: int = 0,
        limit: int = 20,
    ) -> tuple[list[Bookmark], int]:
        filters = [Bookmark.user_id == user_id]
        if entity_type:
            filters.append(Bookmark.entity_type == entity_type)
        if collection:
            filters.append(Bookmark.collection_name == collection)

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Bookmark)
            .where(and_(*filters))
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Bookmark)
            .where(and_(*filters))
            .order_by(desc(Bookmark.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def add_bookmark(
        self,
        user_id: uuid.UUID,
        entity_type: str,
        entity_id: uuid.UUID,
        collection: str = "default",
    ) -> Bookmark:
        bookmark = Bookmark(
            user_id=user_id,
            entity_type=entity_type,
            entity_id=entity_id,
            collection_name=collection,
        )
        self.db.add(bookmark)
        await self.db.flush()
        await self.db.refresh(bookmark)
        return bookmark

    async def remove_bookmark(
        self, user_id: uuid.UUID, entity_type: str, entity_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(Bookmark).where(
                Bookmark.user_id == user_id,
                Bookmark.entity_type == entity_type,
                Bookmark.entity_id == entity_id,
            )
        )
        bookmark = result.scalar_one_or_none()
        if not bookmark:
            return False
        await self.db.delete(bookmark)
        await self.db.flush()
        return True

    async def is_bookmarked(
        self, user_id: uuid.UUID, entity_type: str, entity_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(
                select(Bookmark)
                .where(
                    Bookmark.user_id == user_id,
                    Bookmark.entity_type == entity_type,
                    Bookmark.entity_id == entity_id,
                )
                .exists()
            )
        )
        return result.scalar_one()

    async def get_collections(self, user_id: uuid.UUID) -> list[str]:
        result = await self.db.execute(
            select(Bookmark.collection_name)
            .where(Bookmark.user_id == user_id)
            .distinct()
        )
        return [row[0] for row in result.all() if row[0]]

    async def delete_collection(
        self, user_id: uuid.UUID, collection: str
    ) -> int:
        result = await self.db.execute(
            select(Bookmark).where(
                Bookmark.user_id == user_id,
                Bookmark.collection_name == collection,
            )
        )
        bookmarks = list(result.scalars().all())
        count = len(bookmarks)
        for bookmark in bookmarks:
            await self.db.delete(bookmark)
        await self.db.flush()
        return count
