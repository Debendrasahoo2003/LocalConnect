from __future__ import annotations

from datetime import datetime, timezone
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, field_validator


class PollCreate(BaseModel):
    post_id: UUID
    question: str = Field(min_length=1, max_length=500)
    is_multiple_choice: bool = False
    is_anonymous: bool = False
    expires_at: Optional[datetime] = None
    options: List[str] = Field(min_length=2, max_length=20)

    @field_validator("options")
    @classmethod
    def unique_options(cls, v: List[str]) -> List[str]:
        stripped = [o.strip() for o in v]
        if len(stripped) != len(set(stripped)):
            raise ValueError("poll options must be unique")
        return stripped


class PollOptionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    text: str
    vote_count: int = 0
    is_selected_by_user: bool = False


class PollResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    post_id: UUID
    question: str
    is_multiple_choice: bool
    is_anonymous: bool
    expires_at: Optional[datetime] = None
    is_expired: bool = False
    options: List[PollOptionResponse]
    total_votes: int = 0
    user_votes: Optional[List[UUID]] = None
    created_at: datetime


class PollVoteRequest(BaseModel):
    poll_option_id: UUID


class PollResultsResponse(BaseModel):
    poll_id: UUID
    question: str
    total_votes: int
    is_multiple_choice: bool
    is_anonymous: bool
    expires_at: Optional[datetime] = None
    is_expired: bool
    options: List["PollOptionResult"]


class PollOptionResult(BaseModel):
    id: UUID
    text: str
    vote_count: int
    percentage: float = 0.0


PollResultsResponse.model_rebuild()
