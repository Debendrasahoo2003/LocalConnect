from uuid import UUID
from fastapi import APIRouter, Depends, Query, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, get_current_user_optional, get_db
from app.core.response import success_response, APIResponse
from app.schemas.post import PostCreate, PostUpdate
from app.schemas.comment import CommentCreate
from app.schemas.reaction import ReactionCreate, ReactionType
from app.schemas.report import ReportCreate
from app.schemas.common import PaginatedResponse
from app.services.post_service import PostService
from app.services.comment_service import CommentService
from app.services.reaction_service import ReactionService
from app.models.user import User

router = APIRouter()


@router.post("/", response_model=APIResponse, status_code=201)
async def create_post(
    data: PostCreate = Depends(),
    images: list[UploadFile] = File(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    service = PostService(db)
    image_urls = None
    if images:
        from app.services.upload_service import UploadService
        upload_service = UploadService(db)
        image_urls = []
        for img in images:
            result = await upload_service.upload_image(img, "posts")
            image_urls.append(result["url"])
    post = await service.create_post(data, current_user.id, image_urls)
    return success_response(data=post.model_dump(), message="Post created")


@router.get("/", response_model=APIResponse)
async def get_feed(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    sort_by: str = Query("created_at"),
    neighborhood_id: str = Query(None),
    post_type: str = Query(None, alias="type"),
    current_user: User = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db),
):
    service = PostService(db)
    filters = {}
    if neighborhood_id:
        filters["neighborhood_id"] = neighborhood_id
    if post_type:
        filters["type"] = post_type
    if current_user:
        result = await service.get_feed(current_user.id, page, page_size, sort_by, filters)
    else:
        from app.models.enums import PostStatus
        from sqlalchemy import select, func, desc, and_
        from app.models.post import Post
        from app.schemas.post import PostListResponse, PostResponse
        from sqlalchemy.orm import joinedload
        conditions = [Post.status == PostStatus.PUBLISHED]
        stmt = select(Post).where(and_(*conditions)).options(joinedload(Post.author), joinedload(Post.images)).offset((page - 1) * page_size).limit(page_size).order_by(desc(Post.created_at))
        items = (await db.execute(stmt)).unique().scalars().all()
        count_stmt = select(func.count(Post.id)).where(and_(*conditions))
        total = (await db.execute(count_stmt)).scalar() or 0
        result = {
            "items": [PostResponse.model_validate(p).model_dump() for p in items],
            "total": total,
            "page": page,
            "page_size": page_size,
            "total_pages": max(1, (total + page_size - 1) // page_size),
        }
    return success_response(data=result)


@router.get("/trending", response_model=APIResponse)
async def get_trending_posts(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    result = await service.get_trending(page, page_size)
    return success_response(data=result.model_dump())


@router.get("/nearby", response_model=APIResponse)
async def get_nearby_posts(lat: float = Query(..., ge=-90, le=90), lng: float = Query(..., ge=-180, le=180), radius: float = Query(10, ge=0.1, le=500), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    result = await service.get_nearby_posts(lat, lng, radius, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/pinned", response_model=APIResponse)
async def get_pinned_posts(neighborhood_id: UUID = Query(None), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    posts = await service.get_pinned_posts(neighborhood_id)
    return success_response(data=[p.model_dump() for p in posts])


@router.get("/sponsored", response_model=APIResponse)
async def get_sponsored_posts(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    result = await service.get_trending(page, page_size)
    return success_response(data=result.model_dump())


@router.get("/hashtag/{hashtag}", response_model=APIResponse)
async def get_posts_by_hashtag(hashtag: str, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    result = await service.get_by_hashtag(hashtag, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/search", response_model=APIResponse)
async def search_posts(query: str = Query(..., min_length=1), page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), neighborhood_id: str = Query(None), post_type: str = Query(None, alias="type"), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    filters = {}
    if neighborhood_id:
        filters["neighborhood_id"] = neighborhood_id
    if post_type:
        filters["type"] = post_type
    result = await service.search_posts(query, page, page_size, filters)
    return success_response(data=result.model_dump())


@router.get("/featured", response_model=APIResponse)
async def get_featured_posts(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    result = await service.get_trending(page, page_size)
    return success_response(data=result.model_dump())


@router.get("/drafts", response_model=APIResponse)
async def get_drafts(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    result = await service.get_drafts(current_user.id, page, page_size)
    return success_response(data=result.model_dump())


@router.get("/scheduled", response_model=APIResponse)
async def get_scheduled_posts(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    from app.models.enums import PostStatus
    from sqlalchemy import select, func, desc, and_
    from app.models.post import Post
    from app.schemas.post import PostListResponse, PostResponse
    from sqlalchemy.orm import joinedload
    conditions = [Post.author_id == current_user.id, Post.status == PostStatus.SCHEDULED]
    stmt = select(Post).where(and_(*conditions)).options(joinedload(Post.author), joinedload(Post.images)).offset((page - 1) * page_size).limit(page_size).order_by(desc(Post.scheduled_at))
    items = (await db.execute(stmt)).unique().scalars().all()
    count_stmt = select(func.count(Post.id)).where(and_(*conditions))
    total = (await db.execute(count_stmt)).scalar() or 0
    result = PostListResponse(items=[PostResponse.model_validate(p) for p in items], total=total, page=page, page_size=page_size, total_pages=max(1, (total + page_size - 1) // page_size))
    return success_response(data=result.model_dump())


@router.get("/{post_id}", response_model=APIResponse)
async def get_post(post_id: UUID, current_user: User = Depends(get_current_user_optional), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    user_id = current_user.id if current_user else None
    post = await service.get_post(post_id, user_id)
    return success_response(data=post.model_dump())


@router.put("/{post_id}", response_model=APIResponse)
async def update_post(post_id: UUID, data: PostUpdate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    post = await service.update_post(post_id, data, current_user.id)
    return success_response(data=post.model_dump(), message="Post updated")


@router.delete("/{post_id}", response_model=APIResponse)
async def delete_post(post_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    await service.delete_post(post_id, current_user.id)
    return success_response(message="Post deleted")


@router.post("/{post_id}/pin", response_model=APIResponse)
async def pin_post(post_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    await service.pin_post(post_id, current_user.id)
    return success_response(message="Post pinned")


@router.delete("/{post_id}/pin", response_model=APIResponse)
async def unpin_post(post_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    await service.unpin_post(post_id)
    return success_response(message="Post unpinned")


@router.post("/{post_id}/archive", response_model=APIResponse)
async def archive_post(post_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    from app.models.enums import PostStatus
    from app.repositories.post_repository import PostRepository
    repo = PostRepository(db)
    post = await repo.get_by_id(post_id)
    if not post or post.author_id != current_user.id:
        from app.core.exceptions import NotFoundException
        raise NotFoundException("Post not found")
    post.status = PostStatus.ARCHIVED
    await db.commit()
    return success_response(message="Post archived")


@router.post("/{post_id}/bookmark", response_model=APIResponse)
async def bookmark_post(post_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    await service.bookmark_post(current_user.id, post_id)
    return success_response(message="Post bookmarked")


@router.delete("/{post_id}/bookmark", response_model=APIResponse)
async def remove_bookmark(post_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    await service.unbookmark_post(current_user.id, post_id)
    return success_response(message="Bookmark removed")


@router.post("/{post_id}/share", response_model=APIResponse)
async def share_post(post_id: UUID, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    await service.share_post(post_id, current_user.id)
    return success_response(message="Post shared")


@router.post("/{post_id}/report", response_model=APIResponse)
async def report_post(post_id: UUID, data: ReportCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = PostService(db)
    await service.report_post(post_id, current_user.id, data.reason, data.description)
    return success_response(message="Post reported")


@router.get("/{post_id}/comments", response_model=APIResponse)
async def get_post_comments(post_id: UUID, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), sort: str = Query("created_at"), db: AsyncSession = Depends(get_db)):
    service = CommentService(db)
    result = await service.get_post_comments(post_id, page, page_size, sort)
    return success_response(data=result.model_dump())


@router.post("/{post_id}/comments", response_model=APIResponse, status_code=201)
async def create_comment(post_id: UUID, data: CommentCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = CommentService(db)
    data.post_id = post_id
    comment = await service.create_comment(data, current_user.id)
    return success_response(data=comment.model_dump(), message="Comment created")


@router.get("/{post_id}/reactions", response_model=APIResponse)
async def get_post_reactions(post_id: UUID, db: AsyncSession = Depends(get_db)):
    service = ReactionService(db)
    counts = await service.get_reaction_counts("POST", post_id)
    return success_response(data=counts)


@router.post("/{post_id}/reactions", response_model=APIResponse)
async def toggle_post_reaction(post_id: UUID, data: ReactionCreate, current_user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    service = ReactionService(db)
    result = await service.toggle_reaction(current_user.id, "POST", post_id, data.reaction_type)
    return success_response(data=result, message="Reaction toggled")
