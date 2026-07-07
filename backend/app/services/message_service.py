from __future__ import annotations

import math
from datetime import datetime, timezone
from typing import Optional
from uuid import UUID

from sqlalchemy import select, func, or_, and_, desc, case
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.core.exceptions import BadRequestException, ForbiddenException, NotFoundException
from app.models.chat_group import ChatGroup
from app.models.chat_group_member import ChatGroupMember
from app.models.enums import ChatGroupType, ChatMemberRole
from app.models.message import Message
from app.repositories.message_repository import MessageRepository
from app.repositories.chat_group_repository import ChatGroupRepository
from app.repositories.chat_group_member_repository import ChatGroupMemberRepository
from app.schemas.message import (
    ChatGroupCreate,
    ChatGroupResponse,
    MessageCreate,
    MessageListResponse,
    MessageResponse,
)
from app.services.base import BaseService


class MessageService(BaseService):
    def __init__(self, db: AsyncSession):
        super().__init__(db)
        self.message_repo = self._get_repo(MessageRepository)
        self.group_repo = self._get_repo(ChatGroupRepository)
        self.group_member_repo = self._get_repo(ChatGroupMemberRepository)

    async def send_message(self, data: MessageCreate, sender_id: UUID) -> Message:
        if data.receiver_id:
            group = await self._get_or_create_direct_chat(sender_id, data.receiver_id)
            group_id = group.id
        elif data.group_id:
            group_id = data.group_id
            member = await self.group_member_repo.get_by_group_and_user(
                group_id, sender_id
            )
            if not member:
                raise ForbiddenException("Not a member of this group")
        else:
            raise BadRequestException("Provide receiver_id or group_id")

        message = await self.message_repo.create(
            sender_id=sender_id,
            receiver_id=data.receiver_id,
            group_id=group_id,
            content=data.content,
            content_type=data.content_type.value,
            file_url=data.file_url,
            thumbnail_url=data.thumbnail_url,
            file_name=data.file_name,
            file_size=data.file_size,
            duration=data.duration,
            reply_to_id=data.reply_to_id,
        )
        await self.commit_and_refresh(message)
        return message

    async def get_conversation(
        self,
        user_id: UUID,
        other_user_id: UUID,
        page: int,
        page_size: int,
    ) -> MessageListResponse:
        conditions = [
            or_(
                and_(
                    Message.sender_id == user_id,
                    Message.receiver_id == other_user_id,
                ),
                and_(
                    Message.sender_id == other_user_id,
                    Message.receiver_id == user_id,
                ),
            ),
            Message.is_deleted.is_(False),
        ]

        stmt = (
            select(Message)
            .where(and_(*conditions))
            .options(
                joinedload(Message.sender),
                joinedload(Message.reply_to),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Message.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Message.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        items.reverse()

        return MessageListResponse(
            items=[MessageResponse.model_validate(m) for m in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_group_messages(
        self,
        group_id: UUID,
        user_id: UUID,
        page: int,
        page_size: int,
    ) -> MessageListResponse:
        member = await self.group_member_repo.get_by_group_and_user(group_id, user_id)
        if not member:
            raise ForbiddenException("Not a member of this group")

        conditions = [
            Message.group_id == group_id,
            Message.is_deleted.is_(False),
        ]

        stmt = (
            select(Message)
            .where(and_(*conditions))
            .options(
                joinedload(Message.sender),
                joinedload(Message.reply_to),
            )
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Message.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Message.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        items.reverse()

        return MessageListResponse(
            items=[MessageResponse.model_validate(m) for m in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def get_recent_chats(
        self, user_id: UUID, page: int, page_size: int
    ) -> list:
        latest_message_subq = (
            select(
                Message.receiver_id,
                Message.group_id,
                func.max(Message.created_at).label("latest_ts"),
            )
            .where(
                or_(
                    Message.sender_id == user_id,
                    Message.receiver_id == user_id,
                )
            )
            .group_by(Message.receiver_id, Message.group_id)
            .subquery()
        )

        direct_messages = (
            select(Message)
            .join(
                latest_message_subq,
                and_(
                    Message.created_at == latest_message_subq.c.latest_ts,
                    or_(
                        Message.receiver_id == latest_message_subq.c.receiver_id,
                        Message.group_id == latest_message_subq.c.group_id,
                    ),
                ),
            )
            .where(
                or_(
                    Message.sender_id == user_id,
                    Message.receiver_id == user_id,
                )
            )
            .options(
                joinedload(Message.sender),
                joinedload(Message.receiver),
            )
            .order_by(desc(Message.created_at))
        )

        result = await self.db.execute(direct_messages)
        chats = result.unique().scalars().all()
        return [MessageResponse.model_validate(m) for m in chats]

    async def mark_messages_read(
        self, user_id: UUID, message_ids: list[UUID]
    ) -> None:
        now = datetime.now(timezone.utc)
        stmt = (
            select(Message)
            .where(
                and_(
                    Message.id.in_(message_ids),
                    Message.receiver_id == user_id,
                )
            )
        )
        result = await self.db.execute(stmt)
        messages = result.scalars().all()

        for message in messages:
            message.is_read = True
            message.read_at = now

        await self.db.commit()

    async def get_unread_count(self, user_id: UUID) -> int:
        stmt = select(func.count(Message.id)).where(
            and_(
                Message.receiver_id == user_id,
                Message.is_read.is_(False),
                Message.is_deleted.is_(False),
            )
        )
        result = await self.db.execute(stmt)
        return result.scalar() or 0

    async def delete_message(self, message_id: UUID, user_id: UUID) -> None:
        message = await self.message_repo.get_by_id(message_id)
        if not message:
            raise NotFoundException("Message not found")
        if message.sender_id != user_id:
            raise ForbiddenException("Not authorized to delete this message")

        message.is_deleted = True
        await self.db.commit()

    async def create_group_chat(
        self, data: ChatGroupCreate, creator_id: UUID
    ) -> ChatGroup:
        group = await self.group_repo.create(
            name=data.name or "Group Chat",
            description=data.description,
            created_by_id=creator_id,
            group_type=data.group_type.value,
        )
        await self.commit_and_refresh(group)

        member = ChatGroupMember(
            group_id=group.id,
            user_id=creator_id,
            role=ChatMemberRole.ADMIN,
        )
        self.db.add(member)

        all_member_ids = set(data.member_ids)
        all_member_ids.discard(creator_id)

        for uid in all_member_ids:
            member = ChatGroupMember(
                group_id=group.id,
                user_id=uid,
                role=ChatMemberRole.MEMBER,
            )
            self.db.add(member)

        await self.db.commit()
        return group

    async def add_group_member(
        self, group_id: UUID, user_id: UUID, adder_id: UUID
    ) -> None:
        adder_member = await self.group_member_repo.get_by_group_and_user(
            group_id, adder_id
        )
        if not adder_member or adder_member.role != ChatMemberRole.ADMIN:
            raise ForbiddenException("Not authorized to add members")

        existing = await self.group_member_repo.get_by_group_and_user(
            group_id, user_id
        )
        if existing:
            return

        member = ChatGroupMember(
            group_id=group_id,
            user_id=user_id,
            role=ChatMemberRole.MEMBER,
        )
        self.db.add(member)
        await self.db.commit()

    async def remove_group_member(
        self, group_id: UUID, user_id: UUID, remover_id: UUID
    ) -> None:
        remover_member = await self.group_member_repo.get_by_group_and_user(
            group_id, remover_id
        )
        if not remover_member or remover_member.role != ChatMemberRole.ADMIN:
            raise ForbiddenException("Not authorized to remove members")

        member = await self.group_member_repo.get_by_group_and_user(group_id, user_id)
        if not member:
            raise NotFoundException("Member not found")

        await self.db.delete(member)
        await self.db.commit()

    async def search_messages(
        self,
        user_id: UUID,
        query: str,
        page: int,
        page_size: int,
    ) -> MessageListResponse:
        conditions = [
            or_(
                Message.sender_id == user_id,
                Message.receiver_id == user_id,
            ),
            Message.content.ilike(f"%{query}%"),
            Message.is_deleted.is_(False),
        ]

        stmt = (
            select(Message)
            .where(and_(*conditions))
            .options(joinedload(Message.sender))
            .offset((page - 1) * page_size)
            .limit(page_size)
            .order_by(desc(Message.created_at))
        )
        result = await self.db.execute(stmt)
        items = result.unique().scalars().all()

        count_stmt = select(func.count(Message.id)).where(and_(*conditions))
        total = (await self.db.execute(count_stmt)).scalar() or 0

        return MessageListResponse(
            items=[MessageResponse.model_validate(m) for m in items],
            total=total,
            page=page,
            page_size=page_size,
            total_pages=max(1, math.ceil(total / page_size)),
        )

    async def _get_or_create_direct_chat(
        self, user1_id: UUID, user2_id: UUID
    ) -> ChatGroup:
        stmt = (
            select(ChatGroup)
            .join(
                ChatGroupMember,
                ChatGroupMember.group_id == ChatGroup.id,
            )
            .where(
                and_(
                    ChatGroup.group_type == ChatGroupType.DIRECT,
                    ChatGroupMember.user_id.in_([user1_id, user2_id]),
                )
            )
            .group_by(ChatGroup.id)
            .having(func.count(ChatGroupMember.id) == 2)
        )
        result = await self.db.execute(stmt)
        group = result.scalars().first()

        if group:
            return group

        group = await self.group_repo.create(
            name="",
            created_by_id=user1_id,
            group_type=ChatGroupType.DIRECT.value,
        )
        await self.commit_and_refresh(group)

        for uid in [user1_id, user2_id]:
            member = ChatGroupMember(
                group_id=group.id,
                user_id=uid,
                role=ChatMemberRole.MEMBER,
            )
            self.db.add(member)

        await self.db.commit()
        return group
