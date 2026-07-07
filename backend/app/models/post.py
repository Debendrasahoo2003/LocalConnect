from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean,
    DateTime,
    Enum,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.enums import (
    ModerationStatus,
    PostStatus,
    PostType,
    Visibility,
)


class Post(Base):
    __tablename__ = "posts"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), primary_key=True, default=uuid.uuid4
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    content: Mapped[str] = mapped_column(Text)
    content_html: Mapped[str | None] = mapped_column(Text, nullable=True)
    author_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("users.id")
    )
    neighborhood_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True), ForeignKey("neighborhoods.id"), nullable=True
    )
    type: Mapped[PostType] = mapped_column(Enum(PostType, create_type=False))
    status: Mapped[PostStatus] = mapped_column(
        Enum(PostStatus, create_type=False), default=PostStatus.PUBLISHED
    )
    visibility: Mapped[Visibility] = mapped_column(
        Enum(Visibility, create_type=False), default=Visibility.NEIGHBORHOOD
    )
    is_pinned: Mapped[bool] = mapped_column(Boolean, default=False)
    is_trending: Mapped[bool] = mapped_column(Boolean, default=False)
    is_sponsored: Mapped[bool] = mapped_column(Boolean, default=False)
    location_lat: Mapped[float | None] = mapped_column(Float, nullable=True)
    location_lng: Mapped[float | None] = mapped_column(Float, nullable=True)
    location_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    hashtags: Mapped[list] = mapped_column(JSON, default=list)
    mentions: Mapped[list] = mapped_column(JSON, default=list)
    tags: Mapped[list] = mapped_column(JSON, default=list)
    like_count: Mapped[int] = mapped_column(Integer, default=0)
    comment_count: Mapped[int] = mapped_column(Integer, default=0)
    share_count: Mapped[int] = mapped_column(Integer, default=0)
    view_count: Mapped[int] = mapped_column(Integer, default=0)
    scheduled_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    edited_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    edit_history: Mapped[list] = mapped_column(JSON, default=list)
    moderation_status: Mapped[ModerationStatus] = mapped_column(
        Enum(ModerationStatus, create_type=False),
        default=ModerationStatus.PENDING,
    )
    moderation_note: Mapped[str | None] = mapped_column(Text, nullable=True)
    ai_category: Mapped[str | None] = mapped_column(String(255), nullable=True)
    ai_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    author: Mapped[User] = relationship(back_populates="posts")
    neighborhood: Mapped[Neighborhood | None] = relationship(
        back_populates="posts"
    )
    images: Mapped[list[PostImage]] = relationship(back_populates="post")
    comments: Mapped[list[Comment]] = relationship(back_populates="post")
    reactions: Mapped[list[Reaction]] = relationship(
        primaryjoin="and_(Reaction.entity_id == Post.id, Reaction.entity_type == 'POST')",
        viewonly=True,
    )
    bookmarks: Mapped[list[Bookmark]] = relationship(
        primaryjoin="and_(Bookmark.entity_id == Post.id, Bookmark.entity_type == 'POST')",
        viewonly=True,
    )
    reports: Mapped[list[Report]] = relationship(
        primaryjoin="and_(Report.entity_id == Post.id, Report.entity_type == 'POST')",
        viewonly=True,
    )

    __table_args__ = (
        Index("ix_posts_author_id", "author_id"),
        Index("ix_posts_neighborhood_id", "neighborhood_id"),
        Index("ix_posts_type", "type"),
        Index("ix_posts_status", "status"),
        Index("ix_posts_created_at", "created_at"),
        Index("ix_posts_moderation_status", "moderation_status"),
        Index("ix_posts_is_pinned", "is_pinned"),
    )



from app.models.user import User
from app.models.neighborhood import Neighborhood
from app.models.post_image import PostImage
from app.models.comment import Comment
from app.models.reaction import Reaction
from app.models.bookmark import Bookmark
from app.models.report import Report
