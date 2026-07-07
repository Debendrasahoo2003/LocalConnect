from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional
from uuid import UUID

from sqlalchemy import select, func, and_, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundException
from app.models.enums import NotificationCategory, NotificationType
from app.models.notification import Notification
from app.models.user import User
from app.repositories.notification_repository import NotificationRepository
from app.schemas.notification import (
    NotificationListResponse,
    NotificationResponse,
)
from app.services.base import BaseService


class NotificationService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.notification_repo = self._get_repo(NotificationRepository)

    async def create_notification(self, **kwargs: Any) -> Notification:
        notification = await self.notification_repo.create(**kwargs)
        await self.commit_and_refresh(notification)
        return notification

    async def notify_post_like(
        self,
        post_author_id: UUID,
        liked_by_id: UUID,
        post_id: UUID,
    ) -> None:
        if post_author_id == liked_by_id:
            return
        notification = Notification(
            user_id=post_author_id,
            type=NotificationType.LIKE,
            title="New like on your post",
            message="Someone liked your post",
            data={"post_id": str(post_id), "liked_by_id": str(liked_by_id)},
            entity_type="post",
            entity_id=post_id,
            sender_id=liked_by_id,
        )
        self.db.add(notification)
        await self.db.commit()

    async def notify_comment(
        self,
        post_author_id: UUID,
        commenter_id: UUID,
        post_id: UUID,
        comment_id: UUID,
    ) -> None:
        if post_author_id == commenter_id:
            return
        notification = Notification(
            user_id=post_author_id,
            type=NotificationType.COMMENT,
            title="New comment on your post",
            message="Someone commented on your post",
            data={
                "post_id": str(post_id),
                "comment_id": str(comment_id),
                "commenter_id": str(commenter_id),
            },
            entity_type="post",
            entity_id=post_id,
            sender_id=commenter_id,
        )
        self.db.add(notification)
        await self.db.commit()

    async def notify_reply(
        self,
        comment_author_id: UUID,
        replier_id: UUID,
        comment_id: UUID,
    ) -> None:
        if comment_author_id == replier_id:
            return
        notification = Notification(
            user_id=comment_author_id,
            type=NotificationType.REPLY,
            title="New reply to your comment",
            message="Someone replied to your comment",
            data={
                "comment_id": str(comment_id),
                "replier_id": str(replier_id),
            },
            entity_type="comment",
            entity_id=comment_id,
            sender_id=replier_id,
        )
        self.db.add(notification)
        await self.db.commit()

    async def notify_mention(
        self,
        mentioned_user_id: UUID,
        mentioned_by_id: UUID,
        entity_type: str,
        entity_id: UUID,
    ) -> None:
        if mentioned_user_id == mentioned_by_id:
            return
        notification = Notification(
            user_id=mentioned_user_id,
            type=NotificationType.MENTION,
            title="You were mentioned",
            message="Someone mentioned you",
            data={
                "entity_type": entity_type,
                "entity_id": str(entity_id),
                "mentioned_by_id": str(mentioned_by_id),
            },
            entity_type=entity_type,
            entity_id=entity_id,
            sender_id=mentioned_by_id,
        )
        self.db.add(notification)
        await self.db.commit()

    async def notify_new_follower(
        self,
        user_id: UUID,
        follower_id: UUID,
    ) -> None:
        notification = Notification(
            user_id=user_id,
            type=NotificationType.FOLLOW,
            title="New follower",
            message="Someone started following you",
            data={"follower_id": str(follower_id)},
            entity_type="user",
            entity_id=follower_id,
            sender_id=follower_id,
        )
        self.db.add(notification)
        await self.db.commit()

    async def notify_event_reminder(
        self,
        event_id: UUID,
        user_id: UUID,
    ) -> None:
        notification = Notification(
            user_id=user_id,
            type=NotificationType.EVENT,
            title="Event reminder",
            message="You have an upcoming event",
            data={"event_id": str(event_id)},
            entity_type="event",
            entity_id=event_id,
        )
        self.db.add(notification)
        await self.db.commit()

    async def notify_marketplace_offer(
        self,
        seller_id: UUID,
        buyer_id: UUID,
        listing_id: UUID,
    ) -> None:
        notification = Notification(
            user_id=seller_id,
            type=NotificationType.MARKETPLACE,
            title="New offer on your listing",
            message="Someone made an offer on your listing",
            data={
                "listing_id": str(listing_id),
                "buyer_id": str(buyer_id),
            },
            entity_type="marketplace_listing",
            entity_id=listing_id,
            sender_id=buyer_id,
        )
        self.db.add(notification)
        await self.db.commit()

    async def notify_safety_alert(
        self,
        neighborhood_id: UUID,
        alert_id: UUID,
        severity: str,
    ) -> None:
        from app.models.neighborhood_member import NeighborhoodMember
        stmt = select(NeighborhoodMember.user_id).where(
            NeighborhoodMember.neighborhood_id == neighborhood_id
        )
        result = await self.db.execute(stmt)
        member_ids = result.scalars().all()

        for uid in member_ids:
            notification = Notification(
                user_id=uid,
                type=NotificationType.SAFETY,
                title=f"Safety alert: {severity}",
                message="A safety alert has been reported in your neighborhood",
                data={
                    "alert_id": str(alert_id),
                    "severity": severity,
                    "neighborhood_id": str(neighborhood_id),
                },
                entity_type="safety_alert",
                entity_id=alert_id,
            )
            self.db.add(notification)

        await self.db.commit()

    async def get_user_notifications(
        self,
        user_id: UUID,
        page: int,
        page_size: int,
        unread_only: bool = False,
    ) -> NotificationListResponse:
        conditions = [Notification.user_id == user_id]
        if unread_only:
            conditions.append(Notification.is_read.is_(False))

        stmt = (
            select(Notification)
            .where(and_(*conditions))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Notification.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.scalars().all()

        count_stmt = select(func.count(Notification.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        unread_count_stmt = select(func.count(Notification.id)).where(
            and_(
                Notification.user_id == user_id,
                Notification.is_read.is_(False),
            )
        )
        unread_count = (await self.db.execute(unread_count_stmt)).scalar() or 0

        return NotificationListResponse(
            items=[NotificationResponse.model_validate(n) for n in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, (total + page_size - 1) // page_size),
            unread_count=unread_count,
        )

    async def get_unread_count(self, user_id: UUID) -> int:
        stmt = select(func.count(Notification.id)).where(
            and_(
                Notification.user_id == user_id,
                Notification.is_read.is_(False),
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar() or 0

    async def mark_read(
        self,
        user_id: UUID,
        notification_ids: list[UUID],
    ) -> None:
        now = datetime.now(timezone.utc)
        stmt = (
            select(Notification)
            .where(
                and_(
                    Notification.id.in_(notification_ids),
                    Notification.user_id == user_id,
                    Notification.is_read.is_(False),
                )
            )
        )
        result = await self.db.execute(stmt)
        notifications = result.scalars().all()

        for n in notifications:
            n.is_read = True
            n.read_at = now

        await self.db.commit()

    async def mark_all_read(self, user_id: UUID) -> None:
        now = datetime.now(timezone.utc)
        stmt = (
            select(Notification)
            .where(
                and_(
                    Notification.user_id == user_id,
                    Notification.is_read.is_(False),
                )
            )
        )
        result = await self.db.execute(stmt)
        notifications = result.scalars().all()

        for n in notifications:
            n.is_read = True
            n.read_at = now

        await self.db.commit()

    async def update_preferences(
        self, user_id: UUID, preferences: dict
    ) -> None:
        from app.models.user import User
        user = await self.db.get(User, user_id)
        if not user:
            raise NotFoundException("User not found")

        if "notification_preferences" in preferences:
            user.notification_preferences = preferences["notification_preferences"]

        await self.db.commit()

    async def send_push_notification(
        self,
        user_id: UUID,
        title: str,
        body: str,
        data: Optional[dict] = None,
    ) -> None:
        pass

    async def send_email_notification(
        self,
        user_id: UUID,
        subject: str,
        template: str,
        context: dict,
    ) -> None:
        pass

    async def send_sms_notification(
        self, user_id: UUID, message: str
    ) -> None:
        pass
