from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserPublic


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=2000)
    post_id: UUID
    parent_id: Optional[UUID] = None


class CommentUpdate(BaseModel):
    content: str = Field(min_length=1, max_length=2000)


class CommentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    content: str
    post_id: UUID
    parent_id: Optional[UUID] = None
    author_id: UUID
    author: Optional[UserPublic] = None
    replies_count: int = 0
    like_count: int = 0
    user_reaction: Optional[str] = None
    is_edited: bool = False
    is_locked: bool = False
    created_at: datetime
    updated_at: datetime


class CommentListResponse(BaseModel):
    items: List[CommentResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
