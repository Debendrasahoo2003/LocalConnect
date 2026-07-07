from enum import Enum, IntEnum
from functools import lru_cache
from typing import List, Optional

from fastapi import Depends, HTTPException, status


class Role(IntEnum):
    GUEST = 0
    RESIDENT = 10
    VERIFIED_RESIDENT = 20
    BUSINESS_OWNER = 30
    MODERATOR = 50
    ADMINISTRATOR = 70
    SUPER_ADMINISTRATOR = 100


class Permission(str, Enum):
    # User management
    USER_READ = "user:read"
    USER_CREATE = "user:create"
    USER_UPDATE = "user:update"
    USER_DELETE = "user:delete"
    USER_VERIFY = "user:verify"
    USER_BAN = "user:ban"

    # Post management
    POST_READ = "post:read"
    POST_CREATE = "post:create"
    POST_UPDATE = "post:update"
    POST_DELETE = "post:delete"
    POST_MODERATE = "post:moderate"
    POST_PIN = "post:pin"
    POST_LOCK = "post:lock"

    # Comment management
    COMMENT_READ = "comment:read"
    COMMENT_CREATE = "comment:create"
    COMMENT_UPDATE = "comment:update"
    COMMENT_DELETE = "comment:delete"
    COMMENT_MODERATE = "comment:moderate"

    # Neighborhood management
    NEIGHBORHOOD_READ = "neighborhood:read"
    NEIGHBORHOOD_CREATE = "neighborhood:create"
    NEIGHBORHOOD_UPDATE = "neighborhood:update"
    NEIGHBORHOOD_DELETE = "neighborhood:delete"
    NEIGHBORHOOD_JOIN = "neighborhood:join"
    NEIGHBORHOOD_MANAGE = "neighborhood:manage"

    # Business management
    BUSINESS_READ = "business:read"
    BUSINESS_CREATE = "business:create"
    BUSINESS_UPDATE = "business:update"
    BUSINESS_DELETE = "business:delete"
    BUSINESS_VERIFY = "business:verify"

    # Marketplace
    MARKETPLACE_READ = "marketplace:read"
    MARKETPLACE_CREATE = "marketplace:create"
    MARKETPLACE_UPDATE = "marketplace:update"
    MARKETPLACE_DELETE = "marketplace:delete"
    MARKETPLACE_MODERATE = "marketplace:moderate"

    # Messaging
    MESSAGE_READ = "message:read"
    MESSAGE_SEND = "message:send"
    MESSAGE_DELETE = "message:delete"
    MESSAGE_MODERATE = "message:moderate"

    # Moderation
    MODERATION_ACCESS = "moderation:access"
    MODERATION_REPORT = "moderation:report"
    MODERATION_RESOLVE = "moderation:resolve"
    MODERATION_OVERRIDE = "moderation:override"

    # Admin
    ADMIN_ACCESS = "admin:access"
    ADMIN_SETTINGS = "admin:settings"
    ADMIN_ANALYTICS = "admin:analytics"
    ADMIN_LOGS = "admin:logs"
    ADMIN_MANAGE_ADMINS = "admin:manage_admins"
    ADMIN_SYSTEM_CONFIG = "admin:system_config"

    # Notification
    NOTIFICATION_READ = "notification:read"
    NOTIFICATION_SEND = "notification:send"
    NOTIFICATION_MANAGE = "notification:manage"

    # Safety
    SAFETY_ALERT_CREATE = "safety:alert_create"
    SAFETY_ALERT_READ = "safety:alert_read"
    SAFETY_ALERT_MODERATE = "safety:alert_moderate"

    # Analytics
    ANALYTICS_READ = "analytics:read"
    ANALYTICS_EXPORT = "analytics:export"


@lru_cache
def _build_role_permissions() -> dict[Role, set[Permission]]:
    return {
        Role.GUEST: {
            Permission.POST_READ,
            Permission.COMMENT_READ,
            Permission.NEIGHBORHOOD_READ,
            Permission.BUSINESS_READ,
            Permission.MARKETPLACE_READ,
            Permission.USER_CREATE,
            Permission.NEIGHBORHOOD_JOIN,
        },
        Role.RESIDENT: {
            Permission.POST_READ,
            Permission.POST_CREATE,
            Permission.POST_UPDATE,
            Permission.POST_DELETE,
            Permission.COMMENT_READ,
            Permission.COMMENT_CREATE,
            Permission.COMMENT_UPDATE,
            Permission.COMMENT_DELETE,
            Permission.NEIGHBORHOOD_READ,
            Permission.NEIGHBORHOOD_JOIN,
            Permission.BUSINESS_READ,
            Permission.MARKETPLACE_READ,
            Permission.MARKETPLACE_CREATE,
            Permission.MARKETPLACE_UPDATE,
            Permission.MARKETPLACE_DELETE,
            Permission.MESSAGE_READ,
            Permission.MESSAGE_SEND,
            Permission.MESSAGE_DELETE,
            Permission.NOTIFICATION_READ,
            Permission.SAFETY_ALERT_READ,
            Permission.SAFETY_ALERT_CREATE,
            Permission.USER_UPDATE,
            Permission.MODERATION_REPORT,
        },
        Role.VERIFIED_RESIDENT: {
            Permission.POST_READ,
            Permission.POST_CREATE,
            Permission.POST_UPDATE,
            Permission.POST_DELETE,
            Permission.POST_PIN,
            Permission.COMMENT_READ,
            Permission.COMMENT_CREATE,
            Permission.COMMENT_UPDATE,
            Permission.COMMENT_DELETE,
            Permission.NEIGHBORHOOD_READ,
            Permission.NEIGHBORHOOD_JOIN,
            Permission.BUSINESS_READ,
            Permission.MARKETPLACE_READ,
            Permission.MARKETPLACE_CREATE,
            Permission.MARKETPLACE_UPDATE,
            Permission.MARKETPLACE_DELETE,
            Permission.MESSAGE_READ,
            Permission.MESSAGE_SEND,
            Permission.MESSAGE_DELETE,
            Permission.NOTIFICATION_READ,
            Permission.SAFETY_ALERT_READ,
            Permission.SAFETY_ALERT_CREATE,
            Permission.USER_UPDATE,
            Permission.MODERATION_REPORT,
        },
        Role.BUSINESS_OWNER: {
            Permission.POST_READ,
            Permission.POST_CREATE,
            Permission.POST_UPDATE,
            Permission.POST_DELETE,
            Permission.POST_PIN,
            Permission.COMMENT_READ,
            Permission.COMMENT_CREATE,
            Permission.COMMENT_UPDATE,
            Permission.COMMENT_DELETE,
            Permission.NEIGHBORHOOD_READ,
            Permission.NEIGHBORHOOD_JOIN,
            Permission.BUSINESS_READ,
            Permission.BUSINESS_CREATE,
            Permission.BUSINESS_UPDATE,
            Permission.BUSINESS_DELETE,
            Permission.MARKETPLACE_READ,
            Permission.MARKETPLACE_CREATE,
            Permission.MARKETPLACE_UPDATE,
            Permission.MARKETPLACE_DELETE,
            Permission.MESSAGE_READ,
            Permission.MESSAGE_SEND,
            Permission.MESSAGE_DELETE,
            Permission.NOTIFICATION_READ,
            Permission.SAFETY_ALERT_READ,
            Permission.SAFETY_ALERT_CREATE,
            Permission.USER_UPDATE,
            Permission.MODERATION_REPORT,
            Permission.ANALYTICS_READ,
        },
        Role.MODERATOR: {
            Permission.POST_READ,
            Permission.POST_CREATE,
            Permission.POST_UPDATE,
            Permission.POST_DELETE,
            Permission.POST_MODERATE,
            Permission.POST_PIN,
            Permission.POST_LOCK,
            Permission.COMMENT_READ,
            Permission.COMMENT_CREATE,
            Permission.COMMENT_UPDATE,
            Permission.COMMENT_DELETE,
            Permission.COMMENT_MODERATE,
            Permission.NEIGHBORHOOD_READ,
            Permission.NEIGHBORHOOD_JOIN,
            Permission.BUSINESS_READ,
            Permission.MARKETPLACE_READ,
            Permission.MARKETPLACE_MODERATE,
            Permission.MESSAGE_READ,
            Permission.MESSAGE_SEND,
            Permission.MESSAGE_DELETE,
            Permission.MESSAGE_MODERATE,
            Permission.MODERATION_ACCESS,
            Permission.MODERATION_REPORT,
            Permission.MODERATION_RESOLVE,
            Permission.NOTIFICATION_READ,
            Permission.NOTIFICATION_SEND,
            Permission.SAFETY_ALERT_READ,
            Permission.SAFETY_ALERT_CREATE,
            Permission.SAFETY_ALERT_MODERATE,
            Permission.USER_READ,
            Permission.USER_BAN,
            Permission.USER_VERIFY,
            Permission.ANALYTICS_READ,
            Permission.MARKETPLACE_DELETE,
            Permission.MARKETPLACE_UPDATE,
            Permission.BUSINESS_VERIFY,
        },
        Role.ADMINISTRATOR: {
            Permission.USER_READ,
            Permission.USER_CREATE,
            Permission.USER_UPDATE,
            Permission.USER_DELETE,
            Permission.USER_VERIFY,
            Permission.USER_BAN,
            Permission.POST_READ,
            Permission.POST_CREATE,
            Permission.POST_UPDATE,
            Permission.POST_DELETE,
            Permission.POST_MODERATE,
            Permission.POST_PIN,
            Permission.POST_LOCK,
            Permission.COMMENT_READ,
            Permission.COMMENT_CREATE,
            Permission.COMMENT_UPDATE,
            Permission.COMMENT_DELETE,
            Permission.COMMENT_MODERATE,
            Permission.NEIGHBORHOOD_READ,
            Permission.NEIGHBORHOOD_CREATE,
            Permission.NEIGHBORHOOD_UPDATE,
            Permission.NEIGHBORHOOD_DELETE,
            Permission.NEIGHBORHOOD_JOIN,
            Permission.NEIGHBORHOOD_MANAGE,
            Permission.BUSINESS_READ,
            Permission.BUSINESS_CREATE,
            Permission.BUSINESS_UPDATE,
            Permission.BUSINESS_DELETE,
            Permission.BUSINESS_VERIFY,
            Permission.MARKETPLACE_READ,
            Permission.MARKETPLACE_CREATE,
            Permission.MARKETPLACE_UPDATE,
            Permission.MARKETPLACE_DELETE,
            Permission.MARKETPLACE_MODERATE,
            Permission.MESSAGE_READ,
            Permission.MESSAGE_SEND,
            Permission.MESSAGE_DELETE,
            Permission.MESSAGE_MODERATE,
            Permission.MODERATION_ACCESS,
            Permission.MODERATION_REPORT,
            Permission.MODERATION_RESOLVE,
            Permission.MODERATION_OVERRIDE,
            Permission.ADMIN_ACCESS,
            Permission.ADMIN_SETTINGS,
            Permission.ADMIN_ANALYTICS,
            Permission.ADMIN_LOGS,
            Permission.NOTIFICATION_READ,
            Permission.NOTIFICATION_SEND,
            Permission.NOTIFICATION_MANAGE,
            Permission.SAFETY_ALERT_READ,
            Permission.SAFETY_ALERT_CREATE,
            Permission.SAFETY_ALERT_MODERATE,
            Permission.ANALYTICS_READ,
            Permission.ANALYTICS_EXPORT,
        },
        Role.SUPER_ADMINISTRATOR: {
            Permission.USER_READ,
            Permission.USER_CREATE,
            Permission.USER_UPDATE,
            Permission.USER_DELETE,
            Permission.USER_VERIFY,
            Permission.USER_BAN,
            Permission.POST_READ,
            Permission.POST_CREATE,
            Permission.POST_UPDATE,
            Permission.POST_DELETE,
            Permission.POST_MODERATE,
            Permission.POST_PIN,
            Permission.POST_LOCK,
            Permission.COMMENT_READ,
            Permission.COMMENT_CREATE,
            Permission.COMMENT_UPDATE,
            Permission.COMMENT_DELETE,
            Permission.COMMENT_MODERATE,
            Permission.NEIGHBORHOOD_READ,
            Permission.NEIGHBORHOOD_CREATE,
            Permission.NEIGHBORHOOD_UPDATE,
            Permission.NEIGHBORHOOD_DELETE,
            Permission.NEIGHBORHOOD_JOIN,
            Permission.NEIGHBORHOOD_MANAGE,
            Permission.BUSINESS_READ,
            Permission.BUSINESS_CREATE,
            Permission.BUSINESS_UPDATE,
            Permission.BUSINESS_DELETE,
            Permission.BUSINESS_VERIFY,
            Permission.MARKETPLACE_READ,
            Permission.MARKETPLACE_CREATE,
            Permission.MARKETPLACE_UPDATE,
            Permission.MARKETPLACE_DELETE,
            Permission.MARKETPLACE_MODERATE,
            Permission.MESSAGE_READ,
            Permission.MESSAGE_SEND,
            Permission.MESSAGE_DELETE,
            Permission.MESSAGE_MODERATE,
            Permission.MODERATION_ACCESS,
            Permission.MODERATION_REPORT,
            Permission.MODERATION_RESOLVE,
            Permission.MODERATION_OVERRIDE,
            Permission.ADMIN_ACCESS,
            Permission.ADMIN_SETTINGS,
            Permission.ADMIN_ANALYTICS,
            Permission.ADMIN_LOGS,
            Permission.ADMIN_MANAGE_ADMINS,
            Permission.ADMIN_SYSTEM_CONFIG,
            Permission.NOTIFICATION_READ,
            Permission.NOTIFICATION_SEND,
            Permission.NOTIFICATION_MANAGE,
            Permission.SAFETY_ALERT_READ,
            Permission.SAFETY_ALERT_CREATE,
            Permission.SAFETY_ALERT_MODERATE,
            Permission.ANALYTICS_READ,
            Permission.ANALYTICS_EXPORT,
        },
    }


role_permissions: dict[Role, set[Permission]] = _build_role_permissions()


def has_permission(role: Role, permission: Permission) -> bool:
    return permission in role_permissions.get(role, set())


def require_permissions(*permissions: Permission):
    from app.core.dependencies import get_current_user as _get_current_user

    async def dependency(
        current_user=Depends(_get_current_user),
    ) -> None:
        user_role = getattr(current_user, "role", None)
        if user_role is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Not authenticated",
            )
        for perm in permissions:
            if not has_permission(user_role, perm):
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Missing required permission: {perm.value}",
                )

    return dependency


def check_role(minimum_role: Role):
    from app.core.dependencies import get_current_user as _get_current_user

    async def dependency(
        current_user=Depends(_get_current_user),
    ) -> None:
        user_role = getattr(current_user, "role", None)
        if user_role is None or user_role < minimum_role:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role {minimum_role.name} or higher required",
            )

    return dependency
