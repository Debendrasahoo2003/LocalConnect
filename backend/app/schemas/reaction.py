from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class ReactionType(str, Enum):
    LIKE = "like"
    LOVE = "love"
    LAUGH = "laugh"
    WOW = "wow"
    SAD = "sad"
    ANGRY = "angry"
    HELPFUL = "helpful"
    THANKFUL = "thankful"


class EntityType(str, Enum):
    POST = "post"
    COMMENT = "comment"


class ReactionCreate(BaseModel):
    entity_type: EntityType
    entity_id: UUID
    reaction_type: ReactionType


class ReactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    reaction_type: ReactionType
    user_id: UUID
    created_at: datetime


class ReactionCountResponse(BaseModel):
    reaction_type: str
    count: int
