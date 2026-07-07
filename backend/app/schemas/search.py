from __future__ import annotations

from enum import Enum
from typing import Any, Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field
from typing_extensions import Literal


class EntityType(str, Enum):
    POSTS = "posts"
    USERS = "users"
    BUSINESSES = "businesses"
    EVENTS = "events"
    MARKETPLACE = "marketplace"
    NEIGHBORHOODS = "neighborhoods"
    COMMENTS = "comments"
    SAFETY_ALERTS = "safety_alerts"


class GlobalSearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=200)
    entity_types: Optional[List[EntityType]] = None
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    sort_by: Optional[str] = None
    sort_order: Literal["asc", "desc"] = "desc"


class SearchSuggestion(BaseModel):
    text: str
    type: EntityType
    priority: int = 0


class SearchResultsResponse(BaseModel):
    query: str
    results: Dict[str, List[Dict[str, Any]]]
    counts: Dict[str, int]
    total_results: int
    page: int
    page_size: int
    total_pages: int


class AutocompleteResponse(BaseModel):
    suggestions: List[SearchSuggestion]
