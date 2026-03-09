import redis.asyncio as redis
import json, os

# Fallback to in-memory if Redis not available
try:
    r = redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"))
    USE_REDIS = True
except:
    memory_store = {}
    USE_REDIS = False

class SessionMemory:
    async def get_session(self, session_id: str) -> dict:
        if USE_REDIS:
            data = await r.get(f"session:{session_id}")
            return json.loads(data.decode()) if data else {}
        return memory_store.get(session_id, {})

    async def update_session(self, session_id: str, data: dict):
        if USE_REDIS:
            await r.setex(f"session:{session_id}", 3600, json.dumps(data))
        else:
            memory_store[session_id] = data
