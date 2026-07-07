from uuid import UUID
from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.response import success_response, APIResponse
from app.schemas.business import (
    BusinessCreate,
    BusinessUpdate,
    PromotionCreate,
    PromotionResponse,
)
from app.schemas.review import ReviewCreate
from app.services.business_service import BusinessService
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=APIResponse, status_code=201)
async def create_business(data: BusinessCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    business = await service.create_business(data, current_user.id)
    return success_response(data=business.model_dump(), message="Business created")


@router.get("/", response_model=APIResponse)
async def browse_businesses(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category_id: UUID = Query(None),
    city: str = Query(None),
    is_verified: bool = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
):
    from app.models.business import Business
    from app.schemas.business import BusinessResponse, BusinessListResponse
    from sqlalchemy import select, func, desc, asc, and_
    from sqlalchemy.orm import joinedload

    conditions = [Business.status == "ACTIVE"]
    if category_id:
        conditions.append(Business.category_id == category_id)
    if city:
        conditions.append(Business.city.ilike(f"%{city}%"))
    if is_verified is not None:
        conditions.append(Business.is_verified.is_(is_verified))

    order_fn = desc if sort_order == "desc" else asc
    sort_col = getattr(Business, sort_by, Business.created_at)

    stmt = select(Business).where(and_(*conditions)).options(joinedload(Business.owner), joinedload(Business.category)).offset((page - 1) * page_size).limit(page_size).order_by(order_fn(sort_col))
    items = (await db.execute(stmt)).unique().scalars().all()
    count_stmt = select(func.count(Business.id)).where(and_(*conditions))
    total = (await db.execute(count_stmt)).scalar() or 0
    result = BusinessListResponse(items=[BusinessResponse.model_validate(b) for b in items], total=total, page=page, page_size=page_size, total_pages=max(1, (total + page_size - 1) // page_size))
    return success_response(data=result.model_dump())


@router.get("/featured", response_model=APIResponse)
async def get_featured_businesses(limit: int = Query(10, ge=1, le=50), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    businesses = await service.get_featured_businesses(limit)
    return success_response(data=[b.model_dump() for b in businesses])


@router.get("/nearby", response_model=APIResponse)
async def get_nearby_businesses(lat: float = Query(..., ge=-90, le=90), lng: float = Query(..., ge=-180, le=180), radius: float = Query(10, ge=0.1, le=500), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    result = await service.get_nearby_businesses(lat, lng, radius, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/top-rated", response_model=APIResponse)
async def get_top_rated_businesses(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    from app.models.business import Business
    from app.schemas.business import BusinessResponse, BusinessListResponse
    from sqlalchemy import select, func, desc, and_
    from sqlalchemy.orm import joinedload

    conditions = [Business.status == "ACTIVE"]
    stmt = select(Business).where(and_(*conditions)).options(joinedload(Business.owner), joinedload(Business.category)).offset((page - 1) * page_size).limit(page_size).order_by(desc(Business.average_rating))
    items = (await db.execute(stmt)).unique().scalars().all()
    count_stmt = select(func.count(Business.id)).where(and_(*conditions))
    total = (await db.execute(count_stmt)).scalar() or 0
    result = BusinessListResponse(items=[BusinessResponse.model_validate(b) for b in items], total=total, page=page, page_size=page_size, total_pages=max(1, (total + page_size - 1) // page_size))
    return success_response(data=result.model_dump())


@router.get("/search", response_model=APIResponse)
async def search_businesses(query: str = Query(..., min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), category_id: UUID = Query(None), city: str = Query(None), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    filters = {}
    if category_id:
        filters["category_id"] = str(category_id)
    if city:
        filters["city"] = city
    result = await service.search_businesses(query, page, page_size, filters)
    return success_response(data=result.model_dump())


@router.get("/{business_id}", response_model=APIResponse)
async def get_business(business_id: str, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    business = await service.get_business(business_id)
    if current_user:
        business.is_followed = False
    return success_response(data=business.model_dump())


@router.put("/{business_id}", response_model=APIResponse)
async def update_business(business_id: UUID, data: BusinessUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    business = await service.update_business(business_id, data, current_user.id)
    return success_response(data=business.model_dump(), message="Business updated")


@router.delete("/{business_id}", response_model=APIResponse)
async def delete_business(business_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    business = await service.get_business(str(business_id))
    if business.owner_id != current_user.id:
        from app.core.exceptions import ForbiddenException
        raise ForbiddenException("Not authorized to delete this business")
    from app.repositories.business_repository import BusinessRepository
    repo = BusinessRepository(db)
    await repo.delete(business_id)
    await db.commit()
    return success_response(message="Business deleted")


@router.post("/{business_id}/follow", response_model=APIResponse)
async def follow_business(business_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    await service.follow_business(current_user.id, business_id)
    return success_response(message="Business followed")


@router.delete("/{business_id}/follow", response_model=APIResponse)
async def unfollow_business(business_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    await service.unfollow_business(current_user.id, business_id)
    return success_response(message="Business unfollowed")


@router.get("/{business_id}/reviews", response_model=APIResponse)
async def get_business_reviews(business_id: UUID, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    result = await service.get_business_reviews(business_id, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/{business_id}/promotions", response_model=APIResponse)
async def get_business_promotions(business_id: UUID, active_only: bool = Query(True), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    promotions = await service.get_business_promotions(business_id, active_only)
    return success_response(data=[p.model_dump() for p in promotions])


@router.post("/{business_id}/promotions", response_model=APIResponse, status_code=201)
async def create_promotion(business_id: UUID, data: PromotionCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    promotion = await service.create_promotion(business_id, data, current_user.id)
    return success_response(data=promotion.model_dump(), message="Promotion created")


@router.put("/{business_id}/promotions/{promotion_id}", response_model=APIResponse)
async def update_promotion(business_id: UUID, promotion_id: UUID, data: PromotionCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    promotion = await service.update_promotion(promotion_id, data, current_user.id)
    return success_response(data=promotion.model_dump(), message="Promotion updated")


@router.delete("/{business_id}/promotions/{promotion_id}", response_model=APIResponse)
async def delete_promotion(business_id: UUID, promotion_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = BusinessService(db)
    await service.delete_promotion(promotion_id, current_user.id)
    return success_response(message="Promotion deleted")


@router.post("/{business_id}/reviews", response_model=APIResponse, status_code=201)
async def create_business_review(business_id: UUID, data: ReviewCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from app.repositories.review_repository import ReviewRepository
    from app.schemas.review import ReviewResponse
    from datetime import datetime, timezone
    repo = ReviewRepository(db)
    review = await repo.create(
        entity_type="BUSINESS",
        entity_id=business_id,
        reviewer_id=current_user.id,
        rating=data.rating,
        content=data.content,
        is_anonymous=data.is_anonymous,
    )
    await db.commit()
    await db.refresh(review)
    return success_response(data=ReviewResponse.model_validate(review).model_dump(), message="Review created")
