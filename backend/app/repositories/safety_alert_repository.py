from __future__ import annotations

from app.models.safety_alert import SafetyAlert
from app.repositories.base import BaseRepository


class SafetyAlertRepository(BaseRepository):
    Model = SafetyAlert
