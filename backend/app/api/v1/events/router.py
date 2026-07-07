from uuid import UUID
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.response import success_response, APIResponse
from app.schemas.event import (
    EventCreate,
    EventUpdate,
    RSVPRequest,
    RSVPStatus,
)
from app.schemas.common import PaginatedResponse
from app.services.event_service import EventService
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=APIResponse, status_code=201)
async def create_event(data: EventCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = EventService(db)
    event = await service.create_event(data, current_user.id)
    return success_response(data=event.model_dump(), message="Event created")


@router.get("/", response_model=APIResponse)
async def browse_events(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: str = Query(None),
    event_type: str = Query(None),
    neighborhood_id: UUID = Query(None),
    sort_by: str = Query("start_date"),
    sort_order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
):
    from app.models.event import Event
    from app.schemas.event import EventResponse, EventListResponse
    from app.models.enums import EventStatus
    from sqlalchemy import select, func, desc, asc, and_
    from sqlalchemy.orm import joinedload

    conditions = [Event.status == EventStatus.PUBLISHED]
    if category:
        conditions.append(Event.category == category)
    if event_type:
        conditions.append(Event.event_type == event_type)
    if neighborhood_id:
        conditions.append(Event.neighborhood_id == neighborhood_id)

    order_fn = desc if sort_order == "desc" else asc
    sort_col = getattr(Event, sort_by, Event.start_date)

    stmt = select(Event).where(and_(*conditions)).options(joinedload(Event.organizer)).offset((page - 1) * page_size).limit(page_size).order_by(order_fn(sort_col))
    items = (await db.execute(stmt)).unique().scalars().all()
    count_stmt = select(func.count(Event.id)).where(and_(*conditions))
    total = (await db.execute(count_stmt)).scalar() or 0
    result = EventListResponse(items=[EventResponse.model_validate(e) for e in items], total=total, page=page, page_size=page_size, total_pages=max(1, (total + page_size - 1) // page_size))
    return success_response(data=result.model_dump())


@router.get("/upcoming", response_model=APIResponse)
async def get_upcoming_events(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = EventService(db)
    result = await service.get_upcoming_events(page, page_size)
    return success_response(data=result.model_dump())


@router.get("/nearby", response_model=APIResponse)
async def get_nearby_events(lat: float = Query(..., ge=-90, le=90), lng: float = Query(..., ge=-180, le=180), radius: float = Query(10, ge=0.1, le=500), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = EventService(db)
    result = await service.get_nearby_events(lat, lng, radius, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/search", response_model=APIResponse)
async def search_events(query: str = Query(..., min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), category: str = Query(None), event_type: str = Query(None), neighborhood_id: UUID = Query(None), db: AsyncSession = Depends(get_db)):
    service = EventService(db)
    filters = {}
    if category:
        filters["category"] = category
    if event_type:
        filters["event_type"] = event_type
    if neighborhood_id:
        filters["neighborhood_id"] = str(neighborhood_id)
    result = await service.search_events(query, page, page_size, filters)
    return success_response(data=result.model_dump())


@router.get("/{event_id}", response_model=APIResponse)
async def get_event(event_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = EventService(db)
    event = await service.get_event(event_id, current_user.id)
    return success_response(data=event.model_dump())


@router.put("/{event_id}", response_model=APIResponse)
async def update_event(event_id: UUID, data: EventUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = EventService(db)
    event = await service.update_event(event_id, data, current_user.id)
    return success_response(data=event.model_dump(), message="Event updated")


@router.delete("/{event_id}", response_model=APIResponse)
async def delete_event(event_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = EventService(db)
    await service.delete_event(event_id, current_user.id)
    return success_response(message="Event deleted")


@router.post("/{event_id}/rsvp", response_model=APIResponse)
async def rsvp_event(event_id: UUID, data: RSVPRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = EventService(db)
    await service.rsvp(event_id, current_user.id, data.status.value)
    return success_response(message="RSVP updated")


@router.get("/{event_id}/attendees", response_model=APIResponse)
async def get_event_attendees(event_id: UUID, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), status: str = Query(None), db: AsyncSession = Depends(get_db)):
    service = EventService(db)
    result = await service.get_attendees(event_id, page, page_size, status)
    return success_response(data=result.model_dump())


@router.post("/{event_id}/cancel", response_model=APIResponse)
async def cancel_event(event_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = EventService(db)
    await service.cancel_event(event_id, current_user.id)
    return success_response(message="Event cancelled")


@router.get("/my", response_model=APIResponse)
async def get_my_events(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    rsvp_status: str = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = EventService(db)
    result = await service.get_user_events(current_user.id, page, page_size, rsvp_status)
    return success_response(data=result.model_dump())
