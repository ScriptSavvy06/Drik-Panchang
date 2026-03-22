import json
from typing import Any, Optional
import redis
from app.core.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

class CacheService:
    def __init__(self):
        self.enabled = settings.use_redis
        self.redis_client = None
        if self.enabled and settings.redis_url:
            try:
                self.redis_client = redis.from_url(settings.redis_url)
                self.redis_client.ping()
                logger.info("Redis cache initialized")
            except Exception as e:
                logger.error(f"Failed to initialize Redis: {e}")
                self.enabled = False

    def get(self, key: str) -> Optional[Any]:
        if not self.enabled or not self.redis_client:
            return None
        try:
            val = self.redis_client.get(key)
            if val:
                return json.loads(val)
        except Exception as e:
            logger.error(f"Redis get error: {e}")
        return None

    def set(self, key: str, value: Any, expire_seconds: int = 86400):
        if not self.enabled or not self.redis_client:
            return
        try:
            self.redis_client.setex(key, expire_seconds, json.dumps(value))
        except Exception as e:
            logger.error(f"Redis set error: {e}")

cache_service = CacheService()
