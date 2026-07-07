from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import MemberRole


class NeighborhoodMember(Base):
    __tablename__ = "neighborhood_members"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    neighborhood_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("neighborhoods.id")
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    role: Mapped[MemberRole] = mapped_column(
        Enum(MemberRole, create_type=False), default=MemberRole.MEMBER
    )
    joined_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=datetime.utcnow
    )
    invited_by_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id"), nullable=True
    )
    is_approved: Mapped[bool] = mapped_column(Boolean, default=True)
    contribution_score: Mapped[int] = mapped_column(Integer, default=0)

    neighborhood: Mapped[Neighborhood] = relationship(back_populates="members")
    user: Mapped[User] = relationship()
    invited_by: Mapped[User | None] = relationship(
        foreign_keys=[invited_by_id]
    )

    __table_args__ = (
        UniqueConstraint(
            "neighborhood_id", "user_id", name="uq_neighborhood_member"
        ),
        Index("ix_neighborhood_members_neighborhood_id", "neighborhood_id"),
        Index("ix_neighborhood_members_user_id", "user_id"),
        Index("ix_neighborhood_members_role", "role"),
    )


from app.models.neighborhood import Neighborhood
from app.models.user import User
