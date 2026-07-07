from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.response import success_response, APIResponse
from app.schemas.comment import CommentCreate, CommentUpdate
from app.schemas.reaction import ReactionCreate
from app.schemas.report import ReportCreate
from app.services.comment_service import CommentService
from app.services.reaction_service import ReactionService
from app.models.user import User

router = APIRouter()


@router.get("/{comment_id}", response_model=APIResponse)
async def get_comment(comment_id: UUID, db: AsyncSession = Depends(get_db)):
    from app.repositories.comment_repository import CommentRepository
    from app.schemas.comment import CommentResponse
    repo = CommentRepository(db)
    comment = await repo.get_by_id(comment_id)
    if not comment:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Comment not found")
    return success_response(data=CommentResponse.model_validate(comment).model_dump())


@router.put("/{comment_id}", response_model=APIResponse)
async def update_comment(comment_id: UUID, data: CommentUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = CommentService(db)
    comment = await service.update_comment(comment_id, data, current_user.id)
    return success_response(data=comment.model_dump(), message="Comment updated")


@router.delete("/{comment_id}", response_model=APIResponse)
async def delete_comment(comment_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = CommentService(db)
    await service.delete_comment(comment_id, current_user.id)
    return success_response(message="Comment deleted")


@router.get("/{comment_id}/replies", response_model=APIResponse)
async def get_comment_replies(comment_id: UUID, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = CommentService(db)
    result = await service.get_replies(comment_id, page, page_size)
    return success_response(data=result.model_dump())


@router.post("/{comment_id}/replies", response_model=APIResponse, status_code=201)
async def create_reply(comment_id: UUID, data: CommentCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = CommentService(db)
    data.parent_id = comment_id
    comment = await service.create_comment(data, current_user.id)
    return success_response(data=comment.model_dump(), message="Reply created")


@router.post("/{comment_id}/report", response_model=APIResponse)
async def report_comment(comment_id: UUID, data: ReportCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = CommentService(db)
    await service.report_comment(comment_id, current_user.id, data.reason)
    return success_response(message="Comment reported")


@router.get("/{comment_id}/reactions", response_model=APIResponse)
async def get_comment_reactions(comment_id: UUID, db: AsyncSession = Depends(get_db)):
    service = ReactionService(db)
    counts = await service.get_reaction_counts("COMMENT", comment_id)
    return success_response(data=counts)


@router.post("/{comment_id}/reactions", response_model=APIResponse)
async def toggle_comment_reaction(comment_id: UUID, data: ReactionCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = ReactionService(db)
    result = await service.toggle_reaction(current_user.id, "COMMENT", comment_id, data.reaction_type)
    return success_response(data=result, message="Reaction toggled")
