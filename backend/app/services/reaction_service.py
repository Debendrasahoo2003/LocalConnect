from __future__ import annotations

from typing import Any
from uuid import UUID

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import BadRequestException
from app.models.enums import ReactionEntityType, ReactionType
from app.models.reaction import Reaction
from app.repositories.reaction_repository import ReactionRepository
from app.services.base import BaseService


class ReactionService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.reaction_repo = self._get_repo(ReactionRepository)

    async def toggle_reaction(
        self,
        user_id: UUID,
        entity_type: str,
        entity_id: UUID,
        reaction_type: str,
    ) -> dict:
        entity_type_enum = ReactionEntityType[entity_type.upper()]
        reaction_type_enum = ReactionType[reaction_type.upper()]

        existing = await self.reaction_repo.get_user_reaction(
            user_id, entity_type_enum.value, entity_id
        )

        if existing:
            if existing.reaction_type == reaction_type_enum:
                await self.db.delete(existing)
                await self.db.commit()
                return {"action": "removed", "reaction_type": reaction_type}
            else:
                existing.reaction_type = reaction_type_enum
                await self.db.commit()
                return {"action": "changed", "reaction_type": reaction_type}
        else:
            reaction = Reaction(
                user_id=user_id,
                entity_type=entity_type_enum,
                entity_id=entity_id,
                reaction_type=reaction_type_enum,
            )
            self.db.add(reaction)
            await self.db.commit()
            return {"action": "added", "reaction_type": reaction_type}

    async def get_reaction_counts(self, entity_type: str, entity_id: UUID) -> dict:
        entity_type_enum = ReactionEntityType[entity_type.upper()]

        stmt = (
            select(
                Reaction.reaction_type,
                func.count(Reaction.id).label("count"),
            )
            .where(
                and_(
                    Reaction.entity_type == entity_type_enum,
                    Reaction.entity_id == entity_id,
                )
            )
            .group_by(Reaction.reaction_type)
        )
        result = await self.db.execute(stmt)
        rows = result.all()

        counts = {}
        for reaction_type in ReactionType:
            counts[reaction_type.value] = 0
        for row in rows:
            counts[row.reaction_type.value] = row.count

        return counts

    async def remove_reaction(
        self,
        user_id: UUID,
        entity_type: str,
        entity_id: UUID,
    ) -> None:
        entity_type_enum = ReactionEntityType[entity_type.upper()]

        existing = await self.reaction_repo.get_user_reaction(
            user_id, entity_type_enum.value, entity_id
        )
        if not existing:
            return

        await self.db.delete(existing)
        await self.db.commit()

    async def has_reacted(
        self,
        user_id: UUID,
        entity_type: str,
        entity_id: UUID,
    ) -> bool:
        entity_type_enum = ReactionEntityType[entity_type.upper()]

        reaction = await self.reaction_repo.get_user_reaction(
            user_id, entity_type_enum.value, entity_id
        )
        return reaction is not None
