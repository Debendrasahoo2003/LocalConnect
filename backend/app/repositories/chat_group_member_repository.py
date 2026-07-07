from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat_group_member import ChatGroupMember
from app.repositories.base import BaseRepository


class ChatGroupMemberRepository(BaseRepository):
    Model = ChatGroupMember

    async def get_by_group_and_user(
        self, group_id: uuid.UUID, user_id: uuid.UUID
    ) -> Optional[ChatGroupMember]:
        result = await self.db.execute(
            select(ChatGroupMember).where(
                ChatGroupMember.group_id == group_id,
                ChatGroupMember.user_id == user_id,
            )
        )
        return result.scalar_one_or_none()
