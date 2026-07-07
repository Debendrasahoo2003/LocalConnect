from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import and_, desc, func, or_, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat_group import ChatGroup
from app.models.chat_group_member import ChatGroupMember
from app.models.enums import ChatGroupType, ChatMemberRole
from app.models.message import Message
from app.repositories.base import BaseRepository


class MessageRepository(BaseRepository):
    Model = Message

    async def get_conversation(
        self,
        user1_id: uuid.UUID,
        user2_id: uuid.UUID,
        skip: int,
        limit: int,
    ) -> tuple[list[Message], int]:
        conversation_filter = or_(
            and_(
                Message.sender_id == user1_id,
                Message.receiver_id == user2_id,
            ),
            and_(
                Message.sender_id == user2_id,
                Message.receiver_id == user1_id,
            ),
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Message)
            .where(conversation_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Message)
            .where(conversation_filter)
            .order_by(desc(Message.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_group_messages(
        self, group_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Message], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Message)
            .where(Message.group_id == group_id)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Message)
            .where(Message.group_id == group_id)
            .order_by(desc(Message.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_recent_chats(
        self, user_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[dict], int]:
        unique_partners = (
            select(Message.sender_id.label('partner_id'))
            .where(
                Message.receiver_id == user_id,
                Message.sender_id.isnot(None),
                Message.is_deleted == False,
            )
            .union(
                select(Message.receiver_id.label('partner_id'))
                .where(
                    Message.sender_id == user_id,
                    Message.receiver_id.isnot(None),
                    Message.is_deleted == False,
                )
            )
            .cte('partners')
        )

        count_q = select(func.count()).select_from(unique_partners)
        total = (await self.db.execute(count_q)).scalar_one()

        partner_q = (
            select(unique_partners.c.partner_id)
            .distinct()
            .offset(skip)
            .limit(limit)
        )
        partner_result = await self.db.execute(partner_q)
        partner_ids = [row[0] for row in partner_result.all()]

        chats = []
        for partner_id in partner_ids:
            msg_q = (
                select(Message)
                .where(
                    or_(
                        and_(
                            Message.sender_id == user_id,
                            Message.receiver_id == partner_id,
                        ),
                        and_(
                            Message.receiver_id == user_id,
                            Message.sender_id == partner_id,
                        ),
                    ),
                    Message.is_deleted == False,
                )
                .order_by(desc(Message.created_at))
                .limit(1)
            )
            msg_result = await self.db.execute(msg_q)
            msg = msg_result.scalar_one_or_none()
            if msg:
                chats.append({
                    'other_user_id': partner_id,
                    'last_message': msg,
                })

        return chats, total

    async def mark_as_read(
        self, message_ids: list[uuid.UUID], user_id: uuid.UUID
    ) -> None:
        await self.db.execute(
            update(Message)
            .where(
                Message.id.in_(message_ids),
                Message.receiver_id == user_id,
            )
            .values(is_read=True, read_at=datetime.utcnow())
        )
        await self.db.flush()

    async def mark_conversation_as_read(
        self, user_id: uuid.UUID, other_user_id: uuid.UUID
    ) -> None:
        await self.db.execute(
            update(Message)
            .where(
                Message.sender_id == other_user_id,
                Message.receiver_id == user_id,
                Message.is_read == False,
            )
            .values(is_read=True, read_at=datetime.utcnow())
        )
        await self.db.flush()

    async def mark_group_as_read(
        self, group_id: uuid.UUID, user_id: uuid.UUID
    ) -> None:
        await self.db.execute(
            update(Message)
            .where(
                Message.group_id == group_id,
                Message.receiver_id != user_id,
                Message.is_read == False,
            )
            .values(is_read=True, read_at=datetime.utcnow())
        )
        await self.db.flush()

        await self.db.execute(
            update(ChatGroupMember)
            .where(
                ChatGroupMember.group_id == group_id,
                ChatGroupMember.user_id == user_id,
            )
            .values(last_read_at=datetime.utcnow())
        )
        await self.db.flush()

    async def get_unread_count(self, user_id: uuid.UUID) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(Message)
            .where(
                Message.receiver_id == user_id,
                Message.is_read == False,
                Message.is_deleted == False,
            )
        )
        return result.scalar_one()

    async def get_conversation_unread_count(
        self, user_id: uuid.UUID, other_user_id: uuid.UUID
    ) -> int:
        result = await self.db.execute(
            select(func.count())
            .select_from(Message)
            .where(
                Message.sender_id == other_user_id,
                Message.receiver_id == user_id,
                Message.is_read == False,
                Message.is_deleted == False,
            )
        )
        return result.scalar_one()

    async def search_messages(
        self,
        user_id: uuid.UUID,
        query: str,
        skip: int,
        limit: int,
    ) -> tuple[list[Message], int]:
        search_filter = and_(
            or_(
                Message.sender_id == user_id,
                Message.receiver_id == user_id,
            ),
            Message.content.ilike(f"%{query}%"),
            Message.is_deleted == False,
        )

        count_result = await self.db.execute(
            select(func.count())
            .select_from(Message)
            .where(search_filter)
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Message)
            .where(search_filter)
            .order_by(desc(Message.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def get_unread_messages(
        self, user_id: uuid.UUID, skip: int, limit: int
    ) -> tuple[list[Message], int]:
        count_result = await self.db.execute(
            select(func.count())
            .select_from(Message)
            .where(
                Message.receiver_id == user_id,
                Message.is_read == False,
                Message.is_deleted == False,
            )
        )
        total = count_result.scalar_one()

        result = await self.db.execute(
            select(Message)
            .where(
                Message.receiver_id == user_id,
                Message.is_read == False,
                Message.is_deleted == False,
            )
            .order_by(desc(Message.created_at))
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all()), total

    async def create_group(self, **kwargs) -> ChatGroup:
        group = ChatGroup(**kwargs)
        self.db.add(group)
        await self.db.flush()
        await self.db.refresh(group)
        return group

    async def get_group(self, group_id: uuid.UUID) -> Optional[ChatGroup]:
        result = await self.db.execute(
            select(ChatGroup).where(ChatGroup.id == group_id)
        )
        return result.scalar_one_or_none()

    async def add_member(
        self, group_id: uuid.UUID, user_id: uuid.UUID, role: str = "MEMBER"
    ) -> ChatGroupMember:
        member = ChatGroupMember(
            group_id=group_id,
            user_id=user_id,
            role=ChatMemberRole(role) if role else ChatMemberRole.MEMBER,
        )
        self.db.add(member)
        await self.db.flush()
        await self.db.refresh(member)
        return member

    async def remove_member(
        self, group_id: uuid.UUID, user_id: uuid.UUID
    ) -> bool:
        result = await self.db.execute(
            select(ChatGroupMember).where(
                ChatGroupMember.group_id == group_id,
                ChatGroupMember.user_id == user_id,
            )
        )
        member = result.scalar_one_or_none()
        if not member:
            return False
        await self.db.delete(member)
        await self.db.flush()
        return True

    async def get_group_members(
        self, group_id: uuid.UUID
    ) -> list[ChatGroupMember]:
        result = await self.db.execute(
            select(ChatGroupMember)
            .where(ChatGroupMember.group_id == group_id)
            .order_by(ChatGroupMember.joined_at)
        )
        return list(result.scalars().all())

    async def get_user_groups(self, user_id: uuid.UUID) -> list[ChatGroup]:
        result = await self.db.execute(
            select(ChatGroup)
            .join(ChatGroupMember, ChatGroup.id == ChatGroupMember.group_id)
            .where(ChatGroupMember.user_id == user_id)
            .order_by(desc(ChatGroup.updated_at))
        )
        return list(result.scalars().all())

    async def get_or_create_direct_chat(
        self, user1_id: uuid.UUID, user2_id: uuid.UUID
    ) -> ChatGroup:
        user1_groups = (
            select(ChatGroupMember.group_id)
            .where(ChatGroupMember.user_id == user1_id)
        )
        user2_groups = (
            select(ChatGroupMember.group_id)
            .where(ChatGroupMember.user_id == user2_id)
        )

        result = await self.db.execute(
            select(ChatGroup)
            .where(
                ChatGroup.id.in_(user1_groups),
                ChatGroup.id.in_(user2_groups),
                ChatGroup.group_type == ChatGroupType.DIRECT,
            )
        )
        existing = result.scalar_one_or_none()
        if existing:
            return existing

        group = ChatGroup(
            name=f"direct_{user1_id}_{user2_id}",
            created_by_id=user1_id,
            group_type=ChatGroupType.DIRECT,
        )
        self.db.add(group)
        await self.db.flush()

        member1 = ChatGroupMember(
            group_id=group.id,
            user_id=user1_id,
            role=ChatMemberRole.MEMBER,
        )
        member2 = ChatGroupMember(
            group_id=group.id,
            user_id=user2_id,
            role=ChatMemberRole.MEMBER,
        )
        self.db.add_all([member1, member2])
        await self.db.flush()
        await self.db.refresh(group)
        return group
