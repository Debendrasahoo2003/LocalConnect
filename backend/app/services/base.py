from __future__ import annotations

from typing import Any, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import Base

ModelType = TypeVar("ModelType", bound=Base)


class BaseService:
    def __init__(self, db: AsyncSession | None = None):
        self.db = db

    def _get_repo(self, repo_class: type) -> Any:
        return repo_class(self.db)

    async def commit_and_refresh(self, obj: Base) -> Base:
        await self.db.commit()
        await self.db.refresh(obj)
        return obj
