from __future__ import annotations

from app.models.offer import Offer
from app.repositories.base import BaseRepository


class OfferRepository(BaseRepository):
    Model = Offer
