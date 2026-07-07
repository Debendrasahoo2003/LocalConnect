from __future__ import annotations

from app.models.chat_group import ChatGroup
from app.repositories.base import BaseRepository


class ChatGroupRepository(BaseRepository):
    Model = ChatGroup
