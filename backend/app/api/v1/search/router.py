from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user_optional, get_db
from app.core.response import success_response, APIResponse
from app.services.search_service import SearchService

router = APIRouter()


@router.get("/global", response_model=APIResponse)
async def global_search(
    query: str = Query(..., min_length=1),
    entity_types: str = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("relevance"),
    sort_order: str = Query("desc"),
    db: AsyncSession = Depends(get_db),
):
    service = SearchService(db)
    types = entity_types.split(",") if entity_types else None
    result = await service.global_search(query, types, page, page_size, sort_by, sort_order)
    return success_response(data=result.model_dump())


@router.get("/users", response_model=APIResponse)
async def search_users(query: str = Query(..., min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = SearchService(db)
    result = await service.search_users(query, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/posts", response_model=APIResponse)
async def search_posts(query: str = Query(..., min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), hashtag: str = Query(None), db: AsyncSession = Depends(get_db)):
    service = SearchService(db)
    filters = {"hashtag": hashtag} if hashtag else None
    result = await service.search_posts(query, page, page_size, filters)
    return success_response(data=result.model_dump())


@router.get("/marketplace", response_model=APIResponse)
async def search_marketplace(
    query: str = Query(..., min_length=1),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category_id: str = Query(None),
    min_price: float = Query(None, ge=0),
    max_price: float = Query(None, ge=0),
    db: AsyncSession = Depends(get_db),
):
    service = SearchService(db)
    filters = {}
    if category_id:
        filters["category_id"] = category_id
    if min_price is not None:
        filters["min_price"] = min_price
    if max_price is not None:
        filters["max_price"] = max_price
    result = await service.search_marketplace(query, page, page_size, filters)
    return success_response(data=result.model_dump())


@router.get("/businesses", response_model=APIResponse)
async def search_businesses(query: str = Query(..., min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), category_id: str = Query(None), city: str = Query(None), db: AsyncSession = Depends(get_db)):
    service = SearchService(db)
    filters = {}
    if category_id:
        filters["category_id"] = category_id
    if city:
        filters["city"] = city
    result = await service.search_businesses(query, page, page_size, filters)
    return success_response(data=result.model_dump())


@router.get("/events", response_model=APIResponse)
async def search_events(query: str = Query(..., min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), category: str = Query(None), event_type: str = Query(None), db: AsyncSession = Depends(get_db)):
    service = SearchService(db)
    filters = {}
    if category:
        filters["category"] = category
    if event_type:
        filters["event_type"] = event_type
    result = await service.search_events(query, page, page_size, filters)
    return success_response(data=result.model_dump())


@router.get("/neighborhoods", response_model=APIResponse)
async def search_neighborhoods(query: str = Query(..., min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = SearchService(db)
    result = await service.search_neighborhoods(query, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/suggestions", response_model=APIResponse)
async def get_search_suggestions(query: str = Query(..., min_length=1), limit: int = Query(5, ge=1, le=20), db: AsyncSession = Depends(get_db)):
    service = SearchService(db)
    result = await service.autocomplete(query, limit)
    return success_response(data=result.model_dump())


@router.get("/trending", response_model=APIResponse)
async def get_trending_searches(limit: int = Query(10, ge=1, le=50), db: AsyncSession = Depends(get_db)):
    service = SearchService(db)
    searches = await service.get_trending_searches(limit)
    hashtags = await service.get_trending_hashtags(limit)
    return success_response(data={"searches": searches, "hashtags": hashtags})
