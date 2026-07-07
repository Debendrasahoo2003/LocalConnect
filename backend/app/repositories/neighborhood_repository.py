from __future__ import annotations

import uuid
from typing import Optional

from sqlalchemy import and_, desc, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.enums import MemberRole
from app.models.neighborhood import Neighborhood
from app.models.neighborhood_member import NeighborhoodMember
from app.repositories.base import BaseRepository


class NeighborhoodRepository(BaseRepository):
    Model = Neighborhood

    async def get_by_slug(self, slug: str) -> Optional[Neighborhood]:
        result = await self.db.execute(
            select(Neighborhood).where(Neighborhood.slug == slug)
        )
        return result.scalar_one_or_none()

    async def search_neighborhoods(
        self, query: str, skip: int, limit: int
    ) -> tuple[list[Neighborhood], int]:
        search_filter = or_(
            Neighborhood.name.ilike(f"%{query}%"),
            Neighborhood.description.ilike(f"%{query}%"),
            Neighborhood.city.ilike(f"%{query}%"),
        )

        count_result = await self.db.execute(
            select(func.count()).select_from(Neighborhood).where(search_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Neighborhood)
            .where(search_filter)
            .order_by(desc(Neighborhood.member_count))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_nearby_neighborhoods(
        self, lat: float, lng: float, radius_km: float
    ) -> list[Neighborhood]:
        lat_rad = func.radians(lat)
        lng_rad = func.radians(lng)
        col_lat = func.radians(Neighborhood.latitude)
        col_lng = func.radians(Neighborhood.longitude)

        haversine = func.acos(
            func.sin(lat_rad) * func.sin(col_lat)
            + func.cos(lat_rad) * func.cos(col_lat) * func.cos(col_lng - lng_rad)
        ) * 6371

        result = await self.db.execute(
            select(Neighborhood)
            .where(haversine <= radius_km)
            .order_by(haversine)
        )
        return list(result.scalars().all())

    async def get_popular_neighborhoods(
        self, skip: int, limit: int
    ) -> tuple[list[Neighborhood], int]:
        count_result = await self.db.execute(
            select(func.count()).select_from(Neighborhood)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Neighborhood)
            .order_by(desc(Neighborhood.member_count))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def is_member(
        self, neighborhood_id: uuid.UUID, user_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(
                select(NeighborhoodMember)
                .where(
                    NeighborhoodMember.neighborhood_id == neighborhood_id,
                    NeighborhoodMember.user_id == user_id,
                )
                .exists()
            )
        )
        return result.scalar_one()

    async def get_members(
        self,
        neighborhood_id: uuid.UUID,
        skip: int,
        limit: int,
        role: Optional[str] = None,
    ) -> tuple[list[NeighborhoodMember], int]:
        filters = [NeighborhoodMember.neighborhood_id == neighborhood_id]
        if role:
            filters.append(NeighborhoodMember.role == role)

        count_result = await self.db.execute(
            select(func.count())
            .select_from(NeighborhoodMember)
            .where(and_(*filters))
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(NeighborhoodMember)
            .where(and_(*filters))
            .order_by(desc(NeighborhoodMember.joined_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def add_member(
        self,
        neighborhood_id: uuid.UUID,
        user_id: uuid.UUID,
        role: str = "MEMBER",
        invited_by: uuid.UUID = None,
    ) -> NeighborhoodMember:
        member = NeighborhoodMember(
            neighborhood_id=neighborhood_id,
            user_id=user_id,
            role=MemberRole(role) if role else MemberRole.MEMBER,
            invited_by_id=invited_by,
        )
        self.db.add(member)
        await self.db.flush()
        await self.db.refresh(member)
        return member

    async def remove_member(
        self, neighborhood_id: uuid.UUID, user_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(NeighborhoodMember).where(
                NeighborhoodMember.neighborhood_id == neighborhood_id,
                NeighborhoodMember.user_id == user_id,
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            return False
        await self.db.delete(member)
        await self.db.flush()
        return True

    async def update_member_role(
        self,
        neighborhood_id: uuid.UUID,
        user_id: uuid.UUID,
        role: str,
    ) -> Optional[NeighborhoodMember]:
        result = await self.db.execute(
            select(NeighborhoodMember).where(
                NeighborhoodMember.neighborhood_id == neighborhood_id,
                NeighborhoodMember.user_id == user_id,
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            return None
        member.role = MemberRole(role) if role else member.role
        await self.db.flush()
        await self.db.refresh(member)
        return member

    async def get_member_count(self, neighborhood_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(NeighborhoodMember)
            .where(NeighborhoodMember.neighborhood_id == neighborhood_id)
        )
        return result.scalar_one()

    async def increment_member_count(
        self, neighborhood_id: uuid.UUID
    ) -> None:
        await self.db.execute(
            update(Neighborhood)
            .where(Neighborhood.id == neighborhood_id)
            .values(member_count=Neighborhood.member_count + 1)
        )
        await self.db.flush()

    async def decrement_member_count(
        self, neighborhood_id: uuid.UUID
    ) -> None:
        await self.db.execute(
            update(Neighborhood)
            .where(Neighborhood.id == neighborhood_id)
            .values(member_count=Neighborhood.member_count - 1)
        )
        await self.db.flush()

    async def get_neighborhood_stats(
        self, neighborhood_id: uuid.UUID
    ) -> dict:
        member_count_result = await self.db.execute(
            select(func.count())
            .select_from(NeighborhoodMember)
            .where(NeighborhoodMember.neighborhood_id == neighborhood_id)
        )
        member_count = member_count_result.scalar_one()

        from app.models.post import Post

        post_count_result = await self.db.execute(
            select(func.count())
            .select_from(Post)
            .where(Post.neighborhood_id == neighborhood_id)
        )
        post_count = post_count_result.scalar_one()

        from app.models.event import Event

        event_count_result = await self.db.execute(
            select(func.count())
            .select_from(Event)
            .where(Event.neighborhood_id == neighborhood_id)
        )
        event_count = event_count_result.scalar_one()

        from app.models.safety_alert import SafetyAlert

        alert_count_result = await self.db.execute(
            select(func.count())
            .select_from(SafetyAlert)
            .where(SafetyAlert.neighborhood_id == neighborhood_id)
        )
        alert_count = alert_count_result.scalar_one()

        return {
            "member_count": member_count,
            "post_count": post_count,
            "event_count": event_count,
            "alert_count": alert_count,
        }

    async def get_pending_requests(
        self, neighborhood_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[NeighborhoodMember], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(NeighborhoodMember)
            .where(
                NeighborhoodMember.neighborhood_id == neighborhood_id,
                NeighborhoodMember.is_approved == False,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(NeighborhoodMember)
            .where(
                NeighborhoodMember.neighborhood_id == neighborhood_id,
                NeighborhoodMember.is_approved == False,
            )
            .order_by(desc(NeighborhoodMember.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def approve_member(
        self, neighborhood_id: uuid.UUID, user_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(NeighborhoodMember).where(
                NeighborhoodMember.neighborhood_id == neighborhood_id,
                NeighborhoodMember.user_id == user_id,
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            return False
        member.is_approved = True
        await self.db.flush()
        return True
