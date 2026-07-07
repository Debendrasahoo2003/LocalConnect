from typing import Optional

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db as get_db_session
from app.core.cache import AsyncRedisCache
from app.core.security import decode_token
from app.core.permissions import Role

security_scheme = HTTPBearer(auto_error=False)


async def get_db() -> AsyncSession:
    async for session in get_db_session():
        yield session


async def get_redis_cache() -> AsyncRedisCache:
    from app.core.cache import get_cache
    return await get_cache()


async def get_current_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
):
    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
            headers={"WWW-Authenticate": "Bearer"},
        )

    token = credentials.credentials
    payload = decode_token(token)
    user_id = payload.get("sub")

    if user_id is None or payload.get("type") != "access":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    from app.models.user import User

    user = await db.get(User, int(user_id))
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated",
        )

    return user


async def get_current_active_user(
    current_user=Depends(get_current_user),
):
    if not getattr(current_user, "is_active", True):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is deactivated",
        )
    return current_user


async def get_current_verified_user(
    current_user=Depends(get_current_active_user),
):
    if not getattr(current_user, "is_verified", False):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email not verified",
        )
    return current_user


async def get_current_admin(
    current_user=Depends(get_current_active_user),
):
    user_role = getattr(current_user, "role", None)
    if user_role not in (Role.ADMINISTRATOR, Role.SUPER_ADMINISTRATOR):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


async def get_current_moderator(
    current_user=Depends(get_current_active_user),
):
    user_role = getattr(current_user, "role", None)
    if user_role < Role.MODERATOR:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Moderator access required",
        )
    return current_user


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_scheme),
    db: AsyncSession = Depends(get_db),
):
    if credentials is None:
        return None

    token = credentials.credentials
    payload = decode_token(token)
    user_id = payload.get("sub")

    if user_id is None or payload.get("type") != "access":
        return None

    from app.models.user import User

    user = await db.get(User, int(user_id))
    if user is None or not user.is_active:
        return None

    return user
