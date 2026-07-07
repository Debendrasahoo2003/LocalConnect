from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    DateTime,
    Enum,
    ForeignKey,
    Index,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import ReactionEntityType, ReactionType


class Reaction(Base):
    __tablename__ = "reactions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    entity_type: Mapped[ReactionEntityType] = mapped_column(
        Enum(ReactionEntityType, create_type=False)
    )
    entity_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), index=True
    )
    reaction_type: Mapped[ReactionType] = mapped_column(
        Enum(ReactionType, create_type=False)
    )

    user: Mapped[User] = relationship(back_populates="reactions")

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "entity_type",
            "entity_id",
            "reaction_type",
            name="uq_user_entity_reaction",
        ),
        Index("ix_reactions_user_id", "user_id"),
        Index("ix_reactions_entity", "entity_type", "entity_id"),
    )



from app.models.user import User
