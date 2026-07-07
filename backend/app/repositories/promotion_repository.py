from __future__ import annotations

from app.models.promotion import Promotion
from app.repositories.base import BaseRepository


class PromotionRepository(BaseRepository):
    Model = Promotion
