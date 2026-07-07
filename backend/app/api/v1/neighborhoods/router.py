from uuid import UUID
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.response import success_response, APIResponse
from app.schemas.neighborhood import (
    NeighborhoodCreate,
    NeighborhoodUpdate,
    NeighborhoodInviteRequest,
    NeighborhoodStats,
)
from app.services.neighborhood_service import NeighborhoodService
from app.models.user import User


class AnnouncementCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    content: str = Field(min_length=1, max_length=5000)
    priority: str = Field(default="NORMAL")

router = APIRouter()


@router.post("/", response_model=APIResponse, status_code=201)
async def create_neighborhood(data: NeighborhoodCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    neighborhood = await service.create_neighborhood(data, current_user.id)
    return success_response(data=neighborhood.model_dump(), message="Neighborhood created")


@router.get("/", response_model=APIResponse)
async def list_neighborhoods(query: str = Query(None, min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    if query:
        result = await service.search_neighborhoods(query, page, page_size)
    else:
        from sqlalchemy import select, func, desc
        from app.models.neighborhood import Neighborhood
        from app.schemas.neighborhood import NeighborhoodResponse
        stmt = select(Neighborhood).offset((page - 1) * page_size).limit(page_size).order_by(desc(Neighborhood.member_count))
        items = (await db.execute(stmt)).scalars().all()
        count_stmt = select(func.count(Neighborhood.id))
        total = (await db.execute(count_stmt)).scalar() or 0
        result = {
            "items": [NeighborhoodResponse.model_validate(n).model_dump() for n in items],
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": max(1, (total + page_size - 1) // page_size),
        }
    return success_response(data=result)


@router.get("/popular", response_model=APIResponse)
async def get_popular_neighborhoods(limit: int = Query(10, ge=1, le=50), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    neighborhoods = await service.get_popular_neighborhoods(limit)
    return success_response(data=[n.model_dump() for n in neighborhoods])


@router.get("/nearby", response_model=APIResponse)
async def get_nearby_neighborhoods(lat: float = Query(..., ge=-90, le=90), lng: float = Query(..., ge=-180, le=180), radius: float = Query(10, ge=0.1, le=500), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    neighborhoods = await service.get_nearby_neighborhoods(lat, lng, radius)
    return success_response(data=[n.model_dump() for n in neighborhoods])


@router.get("/{neighborhood_id}", response_model=APIResponse)
async def get_neighborhood(neighborhood_id: str, db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    neighborhood = await service.get_neighborhood(neighborhood_id)
    return success_response(data=neighborhood.model_dump())


@router.put("/{neighborhood_id}", response_model=APIResponse)
async def update_neighborhood(neighborhood_id: UUID, data: NeighborhoodUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    neighborhood = await service.update_neighborhood(neighborhood_id, data, current_user.id)
    return success_response(data=neighborhood.model_dump(), message="Neighborhood updated")


@router.delete("/{neighborhood_id}", response_model=APIResponse)
async def delete_neighborhood(neighborhood_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    await service.neighborhood_repo.delete(neighborhood_id)
    await db.commit()
    return success_response(message="Neighborhood deleted")


@router.post("/{neighborhood_id}/join", response_model=APIResponse)
async def join_neighborhood(neighborhood_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    await service.join_neighborhood(neighborhood_id, current_user.id)
    return success_response(message="Joined neighborhood")


@router.post("/{neighborhood_id}/leave", response_model=APIResponse)
async def leave_neighborhood(neighborhood_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    await service.leave_neighborhood(neighborhood_id, current_user.id)
    return success_response(message="Left neighborhood")


@router.get("/{neighborhood_id}/members", response_model=APIResponse)
async def get_neighborhood_members(neighborhood_id: UUID, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), role: str = Query(None), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    result = await service.get_members(neighborhood_id, page, page_size, role)
    return success_response(data=result.model_dump())


@router.put("/{neighborhood_id}/members/{user_id}/role", response_model=APIResponse)
async def update_member_role(neighborhood_id: UUID, user_id: UUID, role: str = Body(..., embed=True), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    await service.update_member_role(neighborhood_id, user_id, role, current_user.id)
    return success_response(message="Member role updated")


@router.post("/{neighborhood_id}/invite", response_model=APIResponse)
async def invite_neighbor(neighborhood_id: UUID, data: NeighborhoodInviteRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    await service.invite_neighbor(neighborhood_id, current_user.id, data.invitee_email)
    return success_response(message="Invitation sent")


@router.get("/{neighborhood_id}/stats", response_model=APIResponse)
async def get_neighborhood_stats(neighborhood_id: UUID, db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    stats = await service.get_stats(neighborhood_id)
    return success_response(data=stats)


@router.post("/{neighborhood_id}/announcements", response_model=APIResponse, status_code=201)
async def create_announcement(neighborhood_id: UUID, data: AnnouncementCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    announcement = await service.create_announcement(neighborhood_id, data, current_user.id)
    return success_response(data=announcement.model_dump(), message="Announcement created")


@router.get("/{neighborhood_id}/announcements", response_model=APIResponse)
async def list_announcements(neighborhood_id: UUID, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = NeighborhoodService(db)
    result = await service.get_announcements(neighborhood_id, page, page_size)
    return success_response(data=result.model_dump())
