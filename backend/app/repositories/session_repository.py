from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import delete as sa_delete, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.session import Session
from app.repositories.base import BaseRepository


class SessionRepository(BaseRepository):
    Model = Session

    async def create_session(self, **kwargs) -> Session:
        session = Session(**kwargs)
        self.db.add(session)
        await self.db.flush()
        await self.db.refresh(session)
        return session

    async def get_by_token(
        self, session_token: str
    ) -> Optional[Session]:
        result = await self.db.execute(
            select(Session).where(Session.session_token == session_token)
        )
        return result.scalar_one_or_none()

    async def update_activity(self, session_id: uuid.UUID) -> None:
        await self.db.execute(
            update(Session)
            .where(Session.id == session_id)
            .values(last_activity_at=datetime.utcnow())
        )
        await self.db.flush()

    async def deactivate_session(self, session_id: uuid.UUID) -> bool:
        result = await self.db.execute(
            update(Session)
            .where(Session.id == session_id)
            .values(is_active=False)
        )
        await self.db.flush()
        return result.rowcount > 0

    async def deactivate_all_user_sessions(
        self,
        user_id: uuid.UUID,
        exclude_session_id: uuid.UUID = None,
    ) -> int:
        filters = [Session.user_id == user_id, Session.is_active == True]
        if exclude_session_id:
            filters.append(Session.id != exclude_session_id)

        result = await self.db.execute(
            update(Session)
            .where(*filters)
            .values(is_active=False)
        )
        await self.db.flush()
        return result.rowcount

    async def get_user_sessions(
        self, user_id: uuid.UUID, active_only: bool = True
    ) -> list[Session]:
        filters = [Session.user_id == user_id]
        if active_only:
            filters.append(Session.is_active == True)

        result = await self.db.execute(
            select(Session)
            .where(*filters)
            .order_by(Session.last_activity_at.desc())
        )
        return list(result.scalars().all())

    async def cleanup_expired_sessions(self) -> int:
        now = datetime.utcnow()
        result = await self.db.execute(
            sa_delete(Session).where(Session.expires_at < now)
        )
        await self.db.flush()
        return result.rowcount
