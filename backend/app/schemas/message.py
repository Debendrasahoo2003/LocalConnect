from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserPublic


class MessageContentType(str, Enum):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    AUDIO = "audio"
    FILE = "file"
    LOCATION = "location"
    LINK = "link"


class ChatGroupType(str, Enum):
    DIRECT = "direct"
    GROUP = "group"
    NEIGHBORHOOD = "neighborhood"


class MessageCreate(BaseModel):
    receiver_id: Optional[UUID] = None
    group_id: Optional[UUID] = None
    content: str = Field(min_length=1, max_length=5000)
    content_type: MessageContentType = MessageContentType.TEXT
    file_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    file_name: Optional[str] = None
    file_size: Optional[int] = None
    duration: Optional[int] = Field(default=None, description="Duration in seconds for audio/video")
    reply_to_id: Optional[UUID] = None


class MessageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    sender_id: UUID
    sender: Optional[UserPublic] = None
    receiver_id: Optional[UUID] = None
    group_id: Optional[UUID] = None
    content: str
    content_type: MessageContentType
    file_url: Optional[str] = None
    thumbnail_url: Optional[str] = None
    file_name: Optional[str] = None
    file_size: Optional[int] = None
    duration: Optional[int] = None
    reply_to_id: Optional[UUID] = None
    reply_to: Optional[MessageResponse] = None
    is_read: bool = False
    read_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class MessageListResponse(BaseModel):
    items: List[MessageResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class ChatGroupCreate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=500)
    group_type: ChatGroupType = ChatGroupType.GROUP
    member_ids: List[UUID] = Field(min_length=1)


class ChatGroupResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    name: Optional[str] = None
    description: Optional[str] = None
    group_type: ChatGroupType
    created_by: UUID
    members: Optional[List[UserPublic]] = None
    member_count: int = 0
    last_message: Optional[MessageResponse] = None
    unread_count: int = 0
    created_at: datetime
    updated_at: datetime


class ChatGroupListResponse(BaseModel):
    items: List[ChatGroupResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class MarkReadRequest(BaseModel):
    message_ids: List[UUID]


class TypingIndicator(BaseModel):
    group_id: Optional[UUID] = None
    receiver_id: Optional[UUID] = None
    is_typing: bool


MessageResponse.model_rebuild()
ChatGroupResponse.model_rebuild()
