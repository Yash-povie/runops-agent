import redis.asyncio as redis
from app.core.config import settings

class RedisClient:
    def __init__(self):
        self.client: redis.Redis = None

    async def connect(self):
        self.client = redis.from_url(settings.REDIS_URL, decode_responses=True)

    async def close(self):
        if self.client:
            await self.client.close()

    async def set_session(self, session_id: str, data: str, expire: int = 86400):
        await self.client.set(f"session:{session_id}", data, ex=expire)

    async def get_session(self, session_id: str):
        return await self.client.get(f"session:{session_id}")

redis_client = RedisClient()
