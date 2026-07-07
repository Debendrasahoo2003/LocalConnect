from uuid import UUID
from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.response import success_response, APIResponse
from app.schemas.message import (
    MessageCreate,
    ChatGroupCreate,
    MarkReadRequest,
)
from app.services.message_service import MessageService
from app.models.user import User

router = APIRouter()


@router.get("/conversations", response_model=APIResponse)
async def get_conversations(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MessageService(db)
    chats = await service.get_recent_chats(current_user.id, 1, 50)
    return success_response(data=[c.model_dump() for c in chats])


@router.get("/conversations/{user_id}", response_model=APIResponse)
async def get_conversation(user_id: UUID, page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MessageService(db)
    result = await service.get_conversation(current_user.id, user_id, page, page_size)
    return success_response(data=result.model_dump())


@router.post("/messages", response_model=APIResponse, status_code=201)
async def send_message(data: MessageCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MessageService(db)
    message = await service.send_message(data, current_user.id)
    return success_response(data=message.model_dump(), message="Message sent")


@router.get("/messages/unread", response_model=APIResponse)
async def get_unread_count(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MessageService(db)
    count = await service.get_unread_count(current_user.id)
    return success_response(data={"count": count})


@router.put("/messages/read", response_model=APIResponse)
async def mark_messages_read(data: MarkReadRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MessageService(db)
    await service.mark_messages_read(current_user.id, data.message_ids)
    return success_response(message="Messages marked as read")


@router.delete("/messages/{message_id}", response_model=APIResponse)
async def delete_message(message_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MessageService(db)
    await service.delete_message(message_id, current_user.id)
    return success_response(message="Message deleted")


@router.get("/messages/search", response_model=APIResponse)
async def search_messages(query: str = Query(..., min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MessageService(db)
    result = await service.search_messages(current_user.id, query, page, page_size)
    return success_response(data=result.model_dump())


@router.post("/groups", response_model=APIResponse, status_code=201)
async def create_group_chat(data: ChatGroupCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MessageService(db)
    group = await service.create_group_chat(data, current_user.id)
    return success_response(data=group.model_dump(), message="Group chat created")


@router.get("/groups", response_model=APIResponse)
async def list_groups(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from app.models.chat_group import ChatGroup
    from app.models.chat_group_member import ChatGroupMember
    from app.schemas.message import ChatGroupResponse, ChatGroupListResponse
    from sqlalchemy import select, func, desc, and_
    from sqlalchemy.orm import joinedload

    subq = select(ChatGroupMember.group_id).where(ChatGroupMember.user_id == current_user.id).subquery()
    conditions = [ChatGroup.id.in_(subq), ChatGroup.group_type != "DIRECT"]
    stmt = select(ChatGroup).where(and_(*conditions)).options(joinedload(ChatGroup.members)).offset((page - 1) * page_size).limit(page_size).order_by(desc(ChatGroup.updated_at))
    items = (await db.execute(stmt)).unique().scalars().all()
    count_stmt = select(func.count(ChatGroup.id)).where(and_(*conditions))
    total = (await db.execute(count_stmt)).scalar() or 0
    result = ChatGroupListResponse(items=[ChatGroupResponse.model_validate(g) for g in items], total=total, page=page, page_size=page_size, total_pages=max(1, (total + page_size - 1) // page_size))
    return success_response(data=result.model_dump())


@router.get("/groups/{group_id}", response_model=APIResponse)
async def get_group_details(group_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from app.models.chat_group import ChatGroup
    from app.schemas.message import ChatGroupResponse
    from app.core.exceptions import ForbiddenException
    from app.models.chat_group_member import ChatGroupMember
    from sqlalchemy import select
    member = await db.execute(select(ChatGroupMember).where(ChatGroupMember.group_id == group_id, ChatGroupMember.user_id == current_user.id))
    if not member.scalar_one_or_none():
        raise ForbiddenException("Not a member of this group")
    group = await db.get(ChatGroup, group_id)
    if not group:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Group not found")
    return success_response(data=ChatGroupResponse.model_validate(group).model_dump())


@router.post("/groups/{group_id}/members", response_model=APIResponse)
async def add_group_member(group_id: UUID, user_id: UUID = Body(..., embed=True), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MessageService(db)
    await service.add_group_member(group_id, user_id, current_user.id)
    return success_response(message="Member added")


@router.delete("/groups/{group_id}/members/{user_id}", response_model=APIResponse)
async def remove_group_member(group_id: UUID, user_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MessageService(db)
    await service.remove_group_member(group_id, user_id, current_user.id)
    return success_response(message="Member removed")


@router.get("/groups/{group_id}/messages", response_model=APIResponse)
async def get_group_messages(group_id: UUID, page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MessageService(db)
    result = await service.get_group_messages(group_id, current_user.id, page, page_size)
    return success_response(data=result.model_dump())
