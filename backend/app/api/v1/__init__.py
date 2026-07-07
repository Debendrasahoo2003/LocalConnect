from fastapi import FastAPI, APIRouter

from app.api.v1.health.router import router as health_router
from app.api.v1.auth.router import router as auth_router
from app.api.v1.users.router import router as users_router
from app.api.v1.neighborhoods.router import router as neighborhoods_router
from app.api.v1.posts.router import router as posts_router
from app.api.v1.comments.router import router as comments_router
from app.api.v1.marketplace.router import router as marketplace_router
from app.api.v1.businesses.router import router as businesses_router
from app.api.v1.events.router import router as events_router
from app.api.v1.safety.router import router as safety_router
from app.api.v1.messaging.router import router as messaging_router
from app.api.v1.notifications.router import router as notifications_router
from app.api.v1.search.router import router as search_router
from app.api.v1.admin.router import router as admin_router
from app.api.v1.moderator.router import router as moderator_router
from app.api.v1.analytics.router import router as analytics_router
from app.api.v1.upload.router import router as upload_router


def register_routers(app: FastAPI) -> None:
    app.include_router(health_router, prefix="/api/v1", tags=["health"])
    app.include_router(auth_router, prefix="/api/v1/auth", tags=["auth"])
    app.include_router(users_router, prefix="/api/v1/users", tags=["users"])
    app.include_router(neighborhoods_router, prefix="/api/v1/neighborhoods", tags=["neighborhoods"])
    app.include_router(posts_router, prefix="/api/v1/posts", tags=["posts"])
    app.include_router(comments_router, prefix="/api/v1/comments", tags=["comments"])
    app.include_router(marketplace_router, prefix="/api/v1/marketplace", tags=["marketplace"])
    app.include_router(businesses_router, prefix="/api/v1/businesses", tags=["businesses"])
    app.include_router(events_router, prefix="/api/v1/events", tags=["events"])
    app.include_router(safety_router, prefix="/api/v1/safety", tags=["safety"])
    app.include_router(messaging_router, prefix="/api/v1/messaging", tags=["messaging"])
    app.include_router(notifications_router, prefix="/api/v1/notifications", tags=["notifications"])
    app.include_router(search_router, prefix="/api/v1/search", tags=["search"])
    app.include_router(admin_router, prefix="/api/v1/admin", tags=["admin"])
    app.include_router(moderator_router, prefix="/api/v1/moderator", tags=["moderator"])
    app.include_router(analytics_router, prefix="/api/v1/analytics", tags=["analytics"])
    app.include_router(upload_router, prefix="/api/v1/upload", tags=["upload"])
