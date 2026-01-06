from __future__ import annotations

from redis.asyncio import Redis


def create_redis(redis_url: str) -> Redis:
    # decode_responses=True so we get str instead of bytes for get/set
    return Redis.from_url(redis_url, decode_responses=True)


async def close_redis(redis: Redis) -> None:
    await redis.close()

