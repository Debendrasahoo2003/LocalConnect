from uuid import UUID
from fastapi import APIRouter, Depends, Query, UploadFile, File, Body
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_db
from app.core.response import success_response, APIResponse
from app.schemas.user import (
    UpdateProfileRequest,
    UserResponse,
    UserPublic,
    UserPreferencesUpdate,
)
from app.schemas.post import PostListResponse
from app.schemas.common import PaginatedResponse
from app.services.user_service import UserService
from app.services.post_service import PostService
from app.models.user import User

router = APIRouter()


@router.get("/me", response_model=APIResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    return success_response(data=UserResponse.model_validate(current_user).model_dump())


@router.put("/me", response_model=APIResponse)
async def update_me(data: UpdateProfileRequest, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    user = await service.update_profile(current_user.id, data)
    return success_response(data=UserResponse.model_validate(user).model_dump(), message="Profile updated")


@router.post("/me/profile-picture", response_model=APIResponse)
async def upload_profile_picture(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    user = await service.upload_profile_picture(current_user.id, file)
    return success_response(data=UserResponse.model_validate(user).model_dump(), message="Profile picture updated")


@router.post("/me/cover-image", response_model=APIResponse)
async def upload_cover_image(file: UploadFile = File(...), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    user = await service.upload_cover_image(current_user.id, file)
    return success_response(data=UserResponse.model_validate(user).model_dump(), message="Cover image updated")


@router.get("/me/posts", response_model=APIResponse)
async def get_my_posts(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    result = await service.get_user_posts(current_user.id, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/me/activity", response_model=APIResponse)
async def get_my_activity(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    result = await service.get_activity(current_user.id, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/{user_id}", response_model=APIResponse)
async def get_user(user_id: UUID, db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    profile = await service.get_public_profile(user_id)
    return success_response(data=profile.model_dump())


@router.get("/{user_id}/posts", response_model=APIResponse)
async def get_user_posts(user_id: UUID, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    result = await service.get_user_posts(user_id, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/{user_id}/followers", response_model=APIResponse)
async def get_followers(user_id: UUID, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    result = await service.get_followers(user_id, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/{user_id}/following", response_model=APIResponse)
async def get_following(user_id: UUID, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    result = await service.get_following(user_id, page, page_size)
    return success_response(data=result.model_dump())


@router.post("/{user_id}/follow", response_model=APIResponse)
async def follow_user(user_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    await service.follow_user(current_user.id, user_id)
    return success_response(message="User followed")


@router.delete("/{user_id}/follow", response_model=APIResponse)
async def unfollow_user(user_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    await service.unfollow_user(current_user.id, user_id)
    return success_response(message="User unfollowed")


@router.get("/nearby", response_model=APIResponse)
async def get_nearby_users(lat: float = Query(..., ge=-90, le=90), lng: float = Query(..., ge=-180, le=180), radius: float = Query(10, ge=0.1, le=500), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    result = await service.get_nearby_users(current_user.id, radius, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/suggested", response_model=APIResponse)
async def get_suggested_users(limit: int = Query(10, ge=1, le=50), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    users = await service.get_suggested_users(current_user.id, limit)
    return success_response(data=[u.model_dump() for u in users])


@router.get("/search", response_model=APIResponse)
async def search_users(query: str = Query(..., min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    result = await service.search_users(query, page, page_size)
    return success_response(data=result.model_dump())


@router.put("/preferences", response_model=APIResponse)
async def update_preferences(data: UserPreferencesUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    await service.update_preferences(current_user.id, data.model_dump(exclude_unset=True))
    return success_response(message="Preferences updated")


@router.delete("/me", response_model=APIResponse)
async def delete_account(current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = UserService(db)
    await service.delete_account(current_user.id)
    return success_response(message="Account deleted")
