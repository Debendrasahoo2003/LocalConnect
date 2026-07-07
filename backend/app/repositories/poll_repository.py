from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import and_, desc, func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.poll import Poll
from app.models.poll_option import PollOption
from app.models.poll_vote import PollVote
from app.repositories.base import BaseRepository


class PollRepository(BaseRepository):
    Model = Poll

    async def get_by_post(self, post_id: uuid.UUID) -> Optional[Poll]:
        result = await self.db.execute(
            select(Poll).where(Poll.post_id == post_id)
        )
        return result.scalar_one_or_none()

    async def get_poll_with_options(
        self, poll_id: uuid.UUID
    ) -> Optional[Poll]:
        result = await self.db.execute(
            select(Poll).where(Poll.id == poll_id)
        )
        poll = result.scalar_one_or_none()
        if poll:
            options_result = await self.db.execute(
                select(PollOption)
                .where(PollOption.poll_id == poll_id)
                .order_by(PollOption.sort_order)
            )
            poll.options = list(options_result.scalars().all())
        return poll

    async def create_poll_with_options(
        self,
        post_id: uuid.UUID,
        question: str,
        options: list[str],
        is_multiple_choice: bool = False,
        is_anonymous: bool = False,
        expires_at: datetime = None,
    ) -> Poll:
        poll = Poll(
            post_id=post_id,
            question=question,
            is_multiple_choice=is_multiple_choice,
            is_anonymous=is_anonymous,
            expires_at=expires_at,
        )
        self.db.add(poll)
        await self.db.flush()

        poll_options = [
            PollOption(
                poll_id=poll.id,
                text=option_text,
                sort_order=idx,
            )
            for idx, option_text in enumerate(options)
        ]
        self.db.add_all(poll_options)
        await self.db.flush()

        poll.options = poll_options
        return poll

    async def vote(
        self,
        poll_id: uuid.UUID,
        poll_option_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> PollVote:
        vote = PollVote(
            poll_id=poll_id,
            poll_option_id=poll_option_id,
            user_id=user_id,
        )
        self.db.add(vote)

        await self.db.execute(
            update(PollOption)
            .where(PollOption.id == poll_option_id)
            .values(vote_count=PollOption.vote_count + 1)
        )
        await self.db.execute(
            update(Poll)
            .where(Poll.id == poll_id)
            .values(total_votes=Poll.total_votes + 1)
        )

        await self.db.flush()
        await self.db.refresh(vote)
        return vote

    async def remove_vote(
        self, poll_id: uuid.UUID, user_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(PollVote).where(
                PollVote.poll_id == poll_id,
                PollVote.user_id == user_id,
            )
        )
        vote = result.scalar_one_or_none()
        if not vote:
            return False

        await self.db.execute(
            update(PollOption)
            .where(PollOption.id == vote.poll_option_id)
            .values(vote_count=PollOption.vote_count - 1)
        )
        await self.db.execute(
            update(Poll)
            .where(Poll.id == poll_id)
            .values(total_votes=Poll.total_votes - 1)
        )

        await self.db.delete(vote)
        await self.db.flush()
        return True

    async def get_user_votes(
        self, poll_id: uuid.UUID, user_id: uuid.UUID
    ) -> list[PollVote]:
        result = await self.db.execute(
            select(PollVote).where(
                PollVote.poll_id == poll_id,
                PollVote.user_id == user_id,
            )
        )
        return list(result.scalars().all())

    async def get_results(self, poll_id: uuid.UUID) -> dict:
        result = await self.db.execute(
            select(Poll).where(Poll.id == poll_id)
        )
        poll = result.scalar_one_or_none()
        if not poll:
            return {}

        options_result = await self.db.execute(
            select(PollOption)
            .where(PollOption.poll_id == poll_id)
            .order_by(PollOption.sort_order)
        )
        options = list(options_result.scalars().all())
        total_votes = poll.total_votes

        options_data = []
        for option in options:
            percentage = (
                round((option.vote_count / total_votes) * 100, 1)
                if total_votes > 0
                else 0.0
            )
            options_data.append({
                "id": option.id,
                "text": option.text,
                "vote_count": option.vote_count,
                "percentage": percentage,
            })

        return {
            "poll_id": poll.id,
            "question": poll.question,
            "is_multiple_choice": poll.is_multiple_choice,
            "is_anonymous": poll.is_anonymous,
            "expires_at": poll.expires_at,
            "total_votes": total_votes,
            "options": options_data,
        }

    async def has_voted(
        self, poll_id: uuid.UUID, user_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(
                select(PollVote)
                .where(
                    PollVote.poll_id == poll_id,
                    PollVote.user_id == user_id,
                )
                .exists()
            )
        )
        return result.scalar_one()
