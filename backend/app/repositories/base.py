from __future__ import annotations

import uuid
from typing import Any, Optional

from sqlalchemy import desc, asc, func, select, exists as sa_exists
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import Base


class BaseRepository:
    Model = None

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, **kwargs) -> Base:
        obj = self.Model(**kwargs)
        self.db.add(obj)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def bulk_create(self, items: list[dict]) -> list[Base]:
        objs = [self.Model(**item) for item in items]
        self.db.add_all(objs)
        await self.db.flush()
        for obj in objs:
            await self.db.refresh(obj)
        return objs

    async def get(self, id: uuid.UUID) -> Optional[Base]:
        result = await self.db.execute(
            select(self.Model).where(self.Model.id == id)
        )
        return result.scalar_one_or_none()

    async def get_multi(
        self,
        skip: int = 0,
        limit: int = 100,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        filters: dict = None,
    ) -> tuple[list[Base], int]:
        query = select(self.Model)
        if filters:
            query = self._apply_filters(query, filters)

        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        query = self._apply_sorting(query, sort_by, sort_order)
        query = query.offset(skip).limit(limit)

        result = await self.db.execute(query)
        items = list(result.scalars().all())
        return items, total

    async def update(self, id: uuid.UUID, **kwargs) -> Optional[Base]:
        obj = await self.get(id)
        if not obj:
            return None
        for key, value in kwargs.items():
            if hasattr(obj, key):
                setattr(obj, key, value)
        await self.db.flush()
        await self.db.refresh(obj)
        return obj

    async def delete(self, id: uuid.UUID) -> bool:
        obj = await self.get(id)
        if not obj:
            return False
        await self.db.delete(obj)
        await self.db.flush()
        return True

    async def soft_delete(self, id: uuid.UUID) -> bool:
        obj = await self.get(id)
        if not obj:
            return False
        if hasattr(obj, 'is_deleted'):
            obj.is_deleted = True
            await self.db.flush()
            await self.db.refresh(obj)
            return True
        return False

    async def count(self, filters: dict = None) -> int:
        query = select(func.count()).select_from(self.Model)
        if filters:
            query = self._apply_filters(query, filters)
        result = await self.db.execute(query)
        return result.scalar_one()

    async def exists(self, id: uuid.UUID) -> bool:
        result = await self.db.execute(
            select(sa_exists().where(self.Model.id == id))
        )
        return result.scalar_one()

    def _apply_filters(self, query, filters: dict):
        for key, value in filters.items():
            if hasattr(self.Model, key):
                column = getattr(self.Model, key)
                if isinstance(value, (list, tuple)):
                    query = query.where(column.in_(value))
                elif value is None:
                    query = query.where(column.is_(None))
                else:
                    query = query.where(column == value)
        return query

    def _apply_sorting(self, query, sort_by: str, sort_order: str):
        if not hasattr(self.Model, sort_by):
            sort_by = "created_at"
        column = getattr(self.Model, sort_by)
        if sort_order.lower() == "asc":
            query = query.order_by(asc(column))
        else:
            query = query.order_by(desc(column))
        return query

    async def paginate(
        self, query, page: int, page_size: int
    ) -> tuple[list[Base], int]:
        count_query = select(func.count()).select_from(query.subquery())
        total_result = await self.db.execute(count_query)
        total = total_result.scalar_one()

        offset = (page - 1) * page_size
        query = query.offset(offset).limit(page_size)

        result = await self.db.execute(query)
        items = list(result.scalars().all())
        return items, total
