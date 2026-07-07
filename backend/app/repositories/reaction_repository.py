from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import and_, func, select, delete as sa_delete
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.reaction import Reaction
from app.repositories.base import BaseRepository


class ReactionRepository(BaseRepository):
    Model = Reaction

    async def get_by_entity(
        self, entity_type: str, entity_id: uuid.UUID
    ) -> list[Reaction]:
        result = await self.db.execute(
            select(Reaction).where(
                Reaction.entity_type == entity_type,
                Reaction.entity_id == entity_id,
            )
        )
        return list(result.scalars().all())

    async def get_user_reaction(
        self, user_id: uuid.UUID, entity_type: str, entity_id: uuid.UUID
    ) -> Optional[Reaction]:
        result = await self.db.execute(
            select(Reaction).where(
                Reaction.user_id == user_id,
                Reaction.entity_type == entity_type,
                Reaction.entity_id == entity_id,
            )
        )
        return result.scalar_one_or_none()

    async def has_reacted(
        self, user_id: uuid.UUID, entity_type: str, entity_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(
                select(Reaction)
                .where(
                    Reaction.user_id == user_id,
                    Reaction.entity_type == entity_type,
                    Reaction.entity_id == entity_id,
                )
                .exists()
            )
        )
        return result.scalar_one()

    async def toggle_reaction(
        self,
        user_id: uuid.UUID,
        entity_type: str,
        entity_id: uuid.UUID,
        reaction_type: str,
    ) -> tuple[Reaction, bool]:
        result = await self.db.execute(
            select(Reaction).where(
                Reaction.user_id == user_id,
                Reaction.entity_type == entity_type,
                Reaction.entity_id == entity_id,
                Reaction.reaction_type == reaction_type,
            )
        )
        existing = result.scalar_one_or_none()

        if existing:
            await self.db.delete(existing)
            await self.db.flush()
            return existing, False

        reaction = Reaction(
            user_id=user_id,
            entity_type=entity_type,
            entity_id=entity_id,
            reaction_type=reaction_type,
        )
        self.db.add(reaction)
        await self.db.flush()
        await self.db.refresh(reaction)
        return reaction, True

    async def get_reaction_counts(
        self, entity_type: str, entity_id: uuid.UUID
    ) -> dict[str, int]:
        result = await self.db.execute(
            select(
                Reaction.reaction_type,
                func.count(Reaction.id).label('count'),
            )
            .where(
                Reaction.entity_type == entity_type,
                Reaction.entity_id == entity_id,
            )
            .group_by(Reaction.reaction_type)
        )
        counts = {}
        for row in result.all():
            counts[row.reaction_type.value] = row.count
        return counts

    async def remove_reaction(
        self,
        user_id: uuid.UUID,
        entity_type: str,
        entity_id: uuid.UUID,
        reaction_type: str,
    ) -> bool:
        result = await self.db.execute(
            select(Reaction).where(
                Reaction.user_id == user_id,
                Reaction.entity_type == entity_type,
                Reaction.entity_id == entity_id,
                Reaction.reaction_type == reaction_type,
            )
        )
        reaction = result.scalar_one_or_none()
        if not reaction:
            return False
        await self.db.delete(reaction)
        await self.db.flush()
        return True
