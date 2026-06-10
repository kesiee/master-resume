"""
Redis connection management.
Uses redis.asyncio for async support.
"""
from typing import Optional
import logging

logger = logging.getLogger(__name__)

_redis_client: Optional[object] = None


async def get_redis():
    """Return (or create) the shared async Redis client."""
    global _redis_client
    if _redis_client is None:
        try:
            import redis.asyncio as redis
            from app.config import settings
            _redis_client = redis.from_url(
                settings.REDIS_URL,
                decode_responses=True,
                socket_connect_timeout=5,
            )
            # Verify connection
            await _redis_client.ping()
            logger.info("Redis connection established: %s", settings.REDIS_URL)
        except Exception as exc:
            logger.warning("Redis unavailable (%s) — quota will use DB fallback", exc)
            _redis_client = None
    return _redis_client


async def close_redis() -> None:
    """Close the Redis connection on app shutdown."""
    global _redis_client
    if _redis_client is not None:
        try:
            await _redis_client.close()
        except Exception:
            pass
        _redis_client = None
