from uuid import UUID
from fastapi import APIRouter, Depends, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.response import success_response, APIResponse
from app.schemas.marketplace import (
    MarketplaceListingCreate,
    MarketplaceListingUpdate,
    OfferCreate,
    OfferUpdate,
)
from app.schemas.report import ReportCreate as MarketplaceReportCreate
from app.services.marketplace_service import MarketplaceService
from app.models.user import User

router = APIRouter()


@router.post("/listings", response_model=APIResponse, status_code=201)
async def create_listing(data: MarketplaceListingCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    listing = await service.create_listing(data, current_user.id)
    return success_response(data=listing.model_dump(), message="Listing created")


@router.get("/listings", response_model=APIResponse)
async def browse_listings(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category_id: UUID = Query(None),
    condition: str = Query(None),
    min_price: float = Query(None, ge=0),
    max_price: float = Query(None, ge=0),
    is_negotiable: bool = Query(None),
    sort_by: str = Query("created_at"),
    sort_order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
):
    from app.models.enums import ListingStatus
    from app.models.marketplace_listing import MarketplaceListing
    from app.schemas.marketplace import MarketplaceListingResponse, MarketplaceListingListResponse
    from sqlalchemy import select, func, desc, asc, and_
    from sqlalchemy.orm import joinedload
    from decimal import Decimal

    conditions = [MarketplaceListing.status == ListingStatus.ACTIVE]
    if category_id:
        conditions.append(MarketplaceListing.category_id == category_id)
    if condition:
        conditions.append(MarketplaceListing.condition == condition)
    if min_price is not None:
        conditions.append(MarketplaceListing.price >= Decimal(str(min_price)))
    if max_price is not None:
        conditions.append(MarketplaceListing.price <= Decimal(str(max_price)))
    if is_negotiable is not None:
        conditions.append(MarketplaceListing.is_negotiable == is_negotiable)

    order_fn = desc if sort_order == "desc" else asc
    sort_col = getattr(MarketplaceListing, sort_by, MarketplaceListing.created_at)

    stmt = select(MarketplaceListing).where(and_(*conditions)).options(joinedload(MarketplaceListing.seller), joinedload(MarketplaceListing.images), joinedload(MarketplaceListing.category)).offset((page - 1) * page_size).limit(page_size).order_by(order_fn(sort_col))
    items = (await db.execute(stmt)).unique().scalars().all()
    count_stmt = select(func.count(MarketplaceListing.id)).where(and_(*conditions))
    total = (await db.execute(count_stmt)).scalar() or 0
    result = MarketplaceListingListResponse(items=[MarketplaceListingResponse.model_validate(i) for i in items], total=total, page=page, page_size=page_size, total_pages=max(1, (total + page_size - 1) // page_size))
    return success_response(data=result.model_dump())


@router.get("/listings/featured", response_model=APIResponse)
async def get_featured_listings(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    from app.models.enums import ListingStatus
    from app.models.marketplace_listing import MarketplaceListing
    from app.schemas.marketplace import MarketplaceListingResponse, MarketplaceListingListResponse
    from sqlalchemy import select, func, desc, and_
    from sqlalchemy.orm import joinedload
    from datetime import datetime, timezone, timedelta

    recent = datetime.now(timezone.utc) - timedelta(days=7)
    conditions = [MarketplaceListing.status == ListingStatus.ACTIVE, MarketplaceListing.created_at >= recent]
    stmt = select(MarketplaceListing).where(and_(*conditions)).options(joinedload(MarketplaceListing.seller), joinedload(MarketplaceListing.images)).offset((page - 1) * page_size).limit(page_size).order_by(desc(MarketplaceListing.view_count))
    items = (await db.execute(stmt)).unique().scalars().all()
    count_stmt = select(func.count(MarketplaceListing.id)).where(and_(*conditions))
    total = (await db.execute(count_stmt)).scalar() or 0
    result = MarketplaceListingListResponse(items=[MarketplaceListingResponse.model_validate(i) for i in items], total=total, page=page, page_size=page_size, total_pages=max(1, (total + page_size - 1) // page_size))
    return success_response(data=result.model_dump())


@router.get("/listings/nearby", response_model=APIResponse)
async def get_nearby_listings(lat: float = Query(..., ge=-90, le=90), lng: float = Query(..., ge=-180, le=180), radius: float = Query(10, ge=0.1, le=500), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    result = await service.get_nearby_listings(lat, lng, radius, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/listings/search", response_model=APIResponse)
async def search_listings(query: str = Query(..., min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), category_id: UUID = Query(None), min_price: float = Query(None, ge=0), max_price: float = Query(None, ge=0), condition: str = Query(None), is_negotiable: bool = Query(None), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    filters = {}
    if category_id:
        filters["category_id"] = str(category_id)
    if condition:
        filters["condition"] = condition
    if min_price is not None:
        filters["min_price"] = min_price
    if max_price is not None:
        filters["max_price"] = max_price
    if is_negotiable is not None:
        filters["is_negotiable"] = is_negotiable
    result = await service.search_listings(query, page, page_size, filters)
    return success_response(data=result.model_dump())


@router.get("/listings/{listing_id}", response_model=APIResponse)
async def get_listing(listing_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    listing = await service.get_listing(listing_id, current_user.id)
    return success_response(data=listing.model_dump())


@router.put("/listings/{listing_id}", response_model=APIResponse)
async def update_listing(listing_id: UUID, data: MarketplaceListingUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    listing = await service.update_listing(listing_id, data, current_user.id)
    return success_response(data=listing.model_dump(), message="Listing updated")


@router.delete("/listings/{listing_id}", response_model=APIResponse)
async def delete_listing(listing_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    await service.delete_listing(listing_id, current_user.id)
    return success_response(message="Listing deleted")


@router.post("/listings/{listing_id}/mark-sold", response_model=APIResponse)
async def mark_listing_sold(listing_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    await service.mark_as_sold(listing_id, current_user.id)
    return success_response(message="Listing marked as sold")


@router.post("/listings/{listing_id}/wishlist", response_model=APIResponse)
async def add_to_wishlist(listing_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    await service.add_to_wishlist(current_user.id, listing_id)
    return success_response(message="Added to wishlist")


@router.delete("/listings/{listing_id}/wishlist", response_model=APIResponse)
async def remove_from_wishlist(listing_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    await service.remove_from_wishlist(current_user.id, listing_id)
    return success_response(message="Removed from wishlist")


@router.post("/listings/{listing_id}/offers", response_model=APIResponse, status_code=201)
async def make_offer(listing_id: UUID, data: OfferCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    offer = await service.make_offer(listing_id, current_user.id, data.amount, data.message)
    return success_response(data=offer.model_dump(), message="Offer made")


@router.get("/listings/{listing_id}/offers", response_model=APIResponse)
async def get_listing_offers(listing_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from app.models.offer import Offer
    from app.schemas.marketplace import OfferResponse
    from sqlalchemy import select, desc
    from sqlalchemy.orm import joinedload
    from app.core.exceptions import ForbiddenException
    from app.models.marketplace_listing import MarketplaceListing
    listing = await db.get(MarketplaceListing, listing_id)
    if not listing or listing.seller_id != current_user.id:
        raise ForbiddenException("Not authorized to view offers")
    stmt = select(Offer).where(Offer.listing_id == listing_id).options(joinedload(Offer.buyer)).order_by(desc(Offer.created_at))
    items = (await db.execute(stmt)).unique().scalars().all()
    return success_response(data=[OfferResponse.model_validate(o).model_dump() for o in items])


@router.put("/offers/{offer_id}", response_model=APIResponse)
async def respond_to_offer(offer_id: UUID, data: OfferUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    from decimal import Decimal
    offer = await service.respond_to_offer(offer_id, current_user.id, data.status or "ACCEPTED", Decimal(str(data.counter_amount)) if data.counter_amount else None)
    return success_response(data=offer.model_dump(), message="Offer updated")


@router.get("/wishlist", response_model=APIResponse)
async def get_wishlist(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    result = await service.get_wishlist(current_user.id, page, page_size)
    return success_response(data=result.model_dump())


@router.post("/listings/{listing_id}/report", response_model=APIResponse)
async def report_listing(listing_id: UUID, data: MarketplaceReportCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = MarketplaceService(db)
    await service.report_listing(listing_id, current_user.id, data.reason)
    return success_response(message="Listing reported")
