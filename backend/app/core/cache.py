from __future__ import annotations

import asyncio
import functools
import hashlib
import inspect
import json
import pickle
from typing import Any, Callable, Optional, TypeVar

from redis.asyncio import Redis as AsyncRedis

from app.core.config import settings

T = TypeVar("T")

redis_client: Optional[AsyncRedis] = None


async def get_redis() -> AsyncRedis:
    global redis_client
    if redis_client is None:
        redis_client = AsyncRedis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True,
        )
    return redis_client


async def close_redis() -> None:
    global redis_client
    if redis_client is not None:
        await redis_client.close()
        redis_client = None


class AsyncRedisCache:
    def __init__(self, redis: AsyncRedis, prefix: str = "lc:"):
        self.redis = redis
        self.prefix = prefix

    def _key(self, key: str) -> str:
        return f"{self.prefix}{key}"

    async def get(self, key: str) -> Optional[Any]:
        data = await self.redis.get(self._key(key))
        if data is None:
            return None
        try:
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            return data

    async def set(
        self,
        key: str,
        value: Any,
        expire: Optional[int] = None,
    ) -> None:
        serialized = json.dumps(value, default=str)
        if expire is not None:
            await self.redis.setex(self._key(key), expire, serialized)
        else:
            await self.redis.set(self._key(key), serialized)

    async def delete(self, key: str) -> None:
        await self.redis.delete(self._key(key))

    async def exists(self, key: str) -> bool:
        return await self.redis.exists(self._key(key)) > 0

    async def expire(self, key: str, seconds: int) -> None:
        await self.redis.expire(self._key(key), seconds)

    async def incr(self, key: str) -> int:
        return await self.redis.incr(self._key(key))

    async def sadd(self, key: str, *values: str) -> None:
        await self.redis.sadd(self._key(key), *values)

    async def srem(self, key: str, *values: str) -> None:
        await self.redis.srem(self._key(key), *values)

    async def smembers(self, key: str) -> set[str]:
        return await self.redis.smembers(self._key(key))

    async def publish(self, channel: str, message: Any) -> None:
        serialized = json.dumps(message, default=str)
        await self.redis.publish(channel, serialized)

    async def hset(self, name: str, key: str, value: Any) -> None:
        serialized = json.dumps(value, default=str)
        await self.redis.hset(self._key(name), key, serialized)

    async def hget(self, name: str, key: str) -> Optional[Any]:
        data = await self.redis.hget(self._key(name), key)
        if data is None:
            return None
        try:
            return json.loads(data)
        except (json.JSONDecodeError, TypeError):
            return data

    async def hgetall(self, name: str) -> dict[str, Any]:
        raw = await self.redis.hgetall(self._key(name))
        result = {}
        for k, v in raw.items():
            try:
                result[k] = json.loads(v)
            except (json.JSONDecodeError, TypeError):
                result[k] = v
        return result

    async def hdel(self, name: str, *keys: str) -> None:
        await self.redis.hdel(self._key(name), *keys)


async def get_cache() -> AsyncRedisCache:
    redis = await get_redis()
    return AsyncRedisCache(redis)


def cached(ttl: int = 300, prefix: Optional[str] = None):
    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            redis = await get_redis()
            cache = AsyncRedisCache(redis, prefix=prefix or "cache:")

            key_parts = [func.__module__, func.__qualname__]
            key_parts.extend(str(a) for a in args)
            key_parts.extend(f"{k}:{v}" for k, v in sorted(kwargs.items()))
            cache_key = hashlib.sha256(":".join(key_parts).encode()).hexdigest()

            cached_value = await cache.get(cache_key)
            if cached_value is not None:
                return cached_value

            result = await func(*args, **kwargs)
            await cache.set(cache_key, result, expire=ttl)
            return result

        return wrapper

    return decorator


async def invalidate_pattern(pattern: str) -> int:
    redis = await get_redis()
    keys = await redis.keys(f"lc:{pattern}")
    if keys:
        return await redis.delete(*keys)
    return 0
