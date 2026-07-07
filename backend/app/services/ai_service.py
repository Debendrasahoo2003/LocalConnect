from __future__ import annotations

from typing import Any
from uuid import UUID

from app.core.config import settings
from app.services.base import BaseService


class AIService(BaseService):
    def __init__(self, db: Any = None):
        super().__init__(db)

    async def detect_spam(self, content: str) -> dict:
        spam_keywords = [
            "buy now", "click here", "free money", "act now",
            "limited offer", "congratulations", "you won",
        ]
        content_lower = content.lower()
        found = [kw for kw in spam_keywords if kw in content_lower]
        is_spam = len(found) >= 2
        return {
            "is_spam": is_spam,
            "confidence": min(1.0, len(found) / len(spam_keywords)) if found else 0.0,
            "reason": ", ".join(found) if found else "No spam indicators found",
        }

    async def detect_toxic_comment(self, content: str) -> dict:
        toxic_keywords = [
            "hate", "kill", "stupid", "idiot", "racist",
            "harass", "threat", "abuse", "attack",
        ]
        content_lower = content.lower()
        found = [kw for kw in toxic_keywords if kw in content_lower]
        is_toxic = len(found) > 0
        return {
            "is_toxic": is_toxic,
            "confidence": min(1.0, len(found) / 3.0),
            "flags": found,
        }

    async def moderate_content(self, content: str) -> dict:
        spam_result = await self.detect_spam(content)
        toxic_result = await self.detect_toxic_comment(content)

        flags = []
        if spam_result["is_spam"]:
            flags.append("spam")
        if toxic_result["is_toxic"]:
            flags.append("toxic")

        is_appropriate = len(flags) == 0
        score = 0.0
        if spam_result["is_spam"]:
            score = max(score, spam_result["confidence"])
        if toxic_result["is_toxic"]:
            score = max(score, toxic_result["confidence"])

        return {
            "is_appropriate": is_appropriate,
            "flags": flags,
            "score": score,
        }

    async def detect_duplicate_post(
        self, content: str, neighborhood_id: UUID
    ) -> dict:
        return {
            "is_duplicate": False,
            "similar_post_id": None,
            "confidence": 0.0,
            "similarity_score": 0.0,
        }

    async def get_smart_recommendations(
        self, user_id: UUID, limit: int = 10
    ) -> list[dict]:
        return []

    async def suggest_communities(
        self, user_id: UUID, limit: int = 5
    ) -> list[dict]:
        return []

    async def suggest_friends(
        self, user_id: UUID, limit: int = 5
    ) -> list[dict]:
        return []

    async def categorize_post(self, content: str) -> str:
        category_keywords = {
            "question": ["?", "how", "what", "why", "when", "where", "who", "help"],
            "recommendation": ["recommend", "suggest", "best", "good", "looking for"],
            "appreciation": ["thank", "thanks", "appreciate", "grateful", "love"],
            "alert": ["alert", "warning", "caution", "danger", "emergency"],
            "lost_and_found": ["lost", "found", "missing"],
            "event": ["event", "meetup", "gathering", "this weekend", "tonight"],
            "marketplace": ["selling", "for sale", "wanted", "buy", "trade"],
        }

        content_lower = content.lower()
        best_category = "general"
        best_score = 0

        for category, keywords in category_keywords.items():
            score = sum(1 for kw in keywords if kw in content_lower)
            if score > best_score:
                best_score = score
                best_category = category

        return best_category

    async def summarize_content(
        self, content: str, max_length: int = 100
    ) -> str:
        if len(content) <= max_length:
            return content
        truncated = content[:max_length]
        last_space = truncated.rfind(" ")
        if last_space > 0:
            truncated = truncated[:last_space]
        return truncated + "..."

    async def generate_writing_suggestions(
        self, partial_content: str
    ) -> list[str]:
        if not partial_content:
            return [
                "What's happening in your neighborhood?",
                "Share a recommendation with your neighbors",
                "Ask your community a question",
            ]

        content_lower = partial_content.lower()
        suggestions = []

        if any(w in content_lower for w in ["recommend", "suggest", "best"]):
            suggestions.append("Consider adding why you recommend this option")
            suggestions.append("Mention your experience level with this")

        if any(w in content_lower for w in ["sell", "selling", "for sale"]):
            suggestions.append("Add the condition and price of the item")
            suggestions.append("Include photos for better engagement")

        if "?" in partial_content:
            suggestions.append("Great question! Tag relevant neighbors for better answers")

        if not suggestions:
            suggestions.append("Add more details to help your neighbors understand")
            suggestions.append("Consider adding a photo to increase engagement")

        return suggestions[:3]
