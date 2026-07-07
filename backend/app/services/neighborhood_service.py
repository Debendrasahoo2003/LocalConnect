from __future__ import annotations

import math
import secrets
from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func, or_, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import (
    BadRequestException,
    ConflictException,
    ForbiddenException,
    NotFoundException,
)
from app.models.announcement import Announcement
from app.models.enums import MemberRole, NotificationType
from app.models.neighborhood import Neighborhood
from app.models.neighborhood_member import NeighborhoodMember
from app.repositories.neighborhood_repository import NeighborhoodRepository
from app.repositories.neighborhood_member_repository import NeighborhoodMemberRepository
from app.repositories.announcement_repository import AnnouncementRepository
from app.repositories.invitation_repository import InvitationRepository
from app.schemas.common import PaginatedResponse
from app.schemas.neighborhood import (
    NeighborhoodCreate,
    NeighborhoodResponse,
    NeighborhoodUpdate,
    NeighborhoodMemberResponse,
    NeighborhoodStats,
)
from app.services.base import BaseService
from app.services.email_service import EmailService
from app.services.notification_service import NotificationService


class NeighborhoodService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.neighborhood_repo = self._get_repo(NeighborhoodRepository)
        self.member_repo = self._get_repo(NeighborhoodMemberRepository)
        self.announcement_repo = self._get_repo(AnnouncementRepository)
        self.invitation_repo = self._get_repo(InvitationRepository)
        self.email_service = EmailService(db)
        self.notification_service = NotificationService(db)

    async def create_neighborhood(
        self, data: NeighborhoodCreate, user_id: UUID
    ) -> Neighborhood:
        slug = data.name.lower().replace(" ", "-").replace("_", "-")
        slug = "".join(c for c in slug if c.isalnum() or c == "-")
        existing = await self.neighborhood_repo.get_by_slug(slug)
        if existing:
            slug = f"{slug}-{secrets.token_hex(3)}"

        neighborhood = await self.neighborhood_repo.create(
            name=data.name,
            slug=slug,
            description=data.description,
            latitude=data.latitude,
            longitude=data.longitude,
            city=data.city,
            state=data.state,
            country=data.country,
            zip_code=data.zip_code,
            is_private=data.is_private,
            created_by_id=user_id,
        )
        await self.commit_and_refresh(neighborhood)

        member = await self.member_repo.create(
            neighborhood_id=neighborhood.id,
            user_id=user_id,
            role=MemberRole.ADMIN,
        )
        await self.db.commit()

        neighborhood.member_count = 1
        await self.db.commit()

        return neighborhood

    async def update_neighborhood(
        self, neighborhood_id: UUID, data: NeighborhoodUpdate, user_id: UUID
    ) -> Neighborhood:
        neighborhood = await self.neighborhood_repo.get_by_id(neighborhood_id)
        if not neighborhood:
            raise NotFoundException("Neighborhood not found")

        member = await self.member_repo.get_by_neighborhood_and_user(
            neighborhood_id, user_id
        )
        if not member or member.role not in (MemberRole.ADMIN, MemberRole.MODERATOR):
            raise ForbiddenException("Not authorized to update this neighborhood")

        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            if hasattr(neighborhood, key):
                setattr(neighborhood, key, value)

        await self.db.commit()
        await self.db.refresh(neighborhood)
        return neighborhood

    async def get_neighborhood(self, neighborhood_id_or_slug: str) -> Neighborhood:
        try:
            uuid_val = UUID(neighborhood_id_or_slug)
            neighborhood = await self.neighborhood_repo.get_by_id(uuid_val)
        except (ValueError, AttributeError):
            neighborhood = await self.neighborhood_repo.get_by_slug(
                neighborhood_id_or_slug
            )

        if not neighborhood:
            raise NotFoundException("Neighborhood not found")
        return neighborhood

    async def search_neighborhoods(
        self, query: str, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(Neighborhood)
            .where(
                or_(
                    Neighborhood.name.ilike(f"%{query}%"),
                    Neighborhood.city.ilike(f"%{query}%"),
                    Neighborhood.state.ilike(f"%{query}%"),
                )
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(Neighborhood.member_count.desc())
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Neighborhood.id)).where(
            or_(
                Neighborhood.name.ilike(f"%{query}%"),
                Neighborhood.city.ilike(f"%{query}%"),
                Neighborhood.state.ilike(f"%{query}%"),
            )
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[NeighborhoodResponse.model_validate(n) for n in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_nearby_neighborhoods(
        self, lat: float, lng: float, radius_km: float
    ) -> list:
        lat_diff = radius_km / 111.0
        lng_diff = radius_km / (111.0 * abs(math.cos(math.radians(lat))) + 0.001)

        stmt = (
            select(Neighborhood)
            .where(
                and_(
                    Neighborhood.latitude >= lat - lat_diff,
                    Neighborhood.latitude <= lat + lat_diff,
                    Neighborhood.longitude >= lng - lng_diff,
                    Neighborhood.longitude <= lng + lng_diff,
                )
            )
            .order_by(Neighborhood.member_count.desc())
        )
        result = await self.db.execute(stmt)
        neighborhoods = result.scalars().all()
        return [NeighborhoodResponse.model_validate(n) for n in neighborhoods]

    async def join_neighborhood(
        self, neighborhood_id: UUID, user_id: UUID
    ) -> None:
        neighborhood = await self.neighborhood_repo.get_by_id(neighborhood_id)
        if not neighborhood:
            raise NotFoundException("Neighborhood not found")

        existing = await self.member_repo.get_by_neighborhood_and_user(
            neighborhood_id, user_id
        )
        if existing:
            raise ConflictException("Already a member")

        member = await self.member_repo.create(
            neighborhood_id=neighborhood_id,
            user_id=user_id,
            role=MemberRole.MEMBER,
        )
        await self.db.commit()

        neighborhood.member_count += 1
        await self.db.commit()

    async def leave_neighborhood(
        self, neighborhood_id: UUID, user_id: UUID
    ) -> None:
        member = await self.member_repo.get_by_neighborhood_and_user(
            neighborhood_id, user_id
        )
        if not member:
            raise NotFoundException("Not a member of this neighborhood")

        await self.db.delete(member)
        await self.db.commit()

        neighborhood = await self.neighborhood_repo.get_by_id(neighborhood_id)
        if neighborhood:
            neighborhood.member_count = max(0, neighborhood.member_count - 1)
            await self.db.commit()

    async def get_members(
        self,
        neighborhood_id: UUID,
        page: int,
        page_size: int,
        role: Optional[str] = None,
    ) -> PaginatedResponse:
        conditions = [NeighborhoodMember.neighborhood_id == neighborhood_id]
        if role:
            conditions.append(NeighborhoodMember.role == MemberRole[role.upper()])

        stmt = (
            select(NeighborhoodMember)
            .where(and_(*conditions))
            .options(joinedload(NeighborhoodMember.user))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(NeighborhoodMember.joined_at))
        )
        result = await self.db.execute(stmt)
        members = result.scalars().all()

        count_stmt = select(func.count(NeighborhoodMember.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        items = []
        for m in members:
            user = m.user
            items.append(
                NeighborhoodMemberResponse(
                    id=m.id,
                    user_id=m.user_id,
                    username=user.username,
                    full_name=user.full_name,
                    profile_picture_url=user.profile_picture_url,
                    role=m.role,
                    joined_at=m.joined_at,
                )
            )

        return PaginatedResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def invite_neighbor(
        self, neighborhood_id: UUID, inviter_id: UUID, invitee_email: str
    ) -> None:
        neighborhood = await self.neighborhood_repo.get_by_id(neighborhood_id)
        if not neighborhood:
            raise NotFoundException("Neighborhood not found")

        member = await self.member_repo.get_by_neighborhood_and_user(
            neighborhood_id, inviter_id
        )
        if not member:
            raise ForbiddenException("Only members can invite others")

        token = secrets.token_urlsafe(32)
        invitation = await self.invitation_repo.create(
            neighborhood_id=neighborhood_id,
            inviter_id=inviter_id,
            invitee_email=invitee_email,
            token=token,
        )
        await self.commit_and_refresh(invitation)

        inviter = await self.db.get(User, inviter_id)
        await self.email_service.send_invite_email(
            inviter_name=inviter.full_name if inviter else "A neighbor",
            invitee_email=invitee_email,
            neighborhood_name=neighborhood.name,
            token=token,
        )

    async def get_stats(self, neighborhood_id: UUID) -> dict:
        neighborhood = await self.neighborhood_repo.get_by_id(neighborhood_id)
        if not neighborhood:
            raise NotFoundException("Neighborhood not found")

        now = datetime.now(timezone.utc)
        return {
            "member_count": neighborhood.member_count,
            "post_count": neighborhood.post_count,
            "event_count": len(neighborhood.events) if neighborhood.events else 0,
            "active_members_7d": 0,
            "active_members_30d": 0,
        }

    async def get_popular_neighborhoods(self, limit: int) -> list:
        stmt = (
            select(Neighborhood)
            .order_by(Neighborhood.member_count.desc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        neighborhoods = result.scalars().all()
        return [NeighborhoodResponse.model_validate(n) for n in neighborhoods]

    async def update_member_role(
        self, neighborhood_id: UUID, user_id: UUID, role: str, actor_id: UUID
    ) -> None:
        actor_member = await self.member_repo.get_by_neighborhood_and_user(
            neighborhood_id, actor_id
        )
        if not actor_member or actor_member.role != MemberRole.ADMIN:
            raise ForbiddenException("Only admins can change roles")

        member = await self.member_repo.get_by_neighborhood_and_user(
            neighborhood_id, user_id
        )
        if not member:
            raise NotFoundException("Member not found")

        member.role = MemberRole[role.upper()]
        await self.db.commit()

    async def get_announcements(
        self, neighborhood_id: UUID, page: int, page_size: int
    ) -> PaginatedResponse:
        stmt = (
            select(Announcement)
            .where(Announcement.neighborhood_id == neighborhood_id)
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Announcement.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Announcement.id)).where(
            Announcement.neighborhood_id == neighborhood_id
        )
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return PaginatedResponse(
            items=[a for a in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def create_announcement(
        self, neighborhood_id: UUID, data: Any, user_id: UUID
    ) -> Announcement:
        member = await self.member_repo.get_by_neighborhood_and_user(
            neighborhood_id, user_id
        )
        if not member or member.role not in (
            MemberRole.ADMIN,
            MemberRole.MODERATOR,
        ):
            raise ForbiddenException("Not authorized to create announcements")

        announcement = await self.announcement_repo.create(
            neighborhood_id=neighborhood_id,
            author_id=user_id,
            title=data.title,
            content=data.content,
            priority=getattr(data, "priority", "NORMAL"),
        )
        await self.commit_and_refresh(announcement)
        return announcement


from app.models.user import User
