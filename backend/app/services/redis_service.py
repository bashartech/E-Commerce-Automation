"""
Redis connection and cache service.
"""
import redis
from typing import Optional
from app.config.settings import settings


class RedisService:
    """Redis service for caching and session management."""

    def __init__(self):
        self.client: Optional[redis.Redis] = None

    def connect(self):
        """Connect to Redis server."""
        try:
            self.client = redis.Redis(
                host=settings.REDIS_URL.split("://")[1].split(":")[0],
                port=int(settings.REDIS_URL.split(":")[-1].split("/")[0]),
                db=int(settings.REDIS_URL.split("/")[-1]),
                password=settings.REDIS_PASSWORD if settings.REDIS_PASSWORD else None,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True
            )
            # Test connection
            self.client.ping()
            print("Redis connected successfully")
        except redis.ConnectionError as e:
            print(f"Redis connection failed: {e}")
            print("Running without Redis - some features may be limited")
            self.client = None
        except Exception as e:
            print(f"Redis error: {e}")
            self.client = None

    def disconnect(self):
        """Disconnect from Redis."""
        if self.client:
            self.client.close()

    def get(self, key: str) -> Optional[str]:
        """Get value from Redis."""
        if not self.client:
            return None
        try:
            return self.client.get(key)
        except Exception as e:
            print(f"Redis GET error: {e}")
            return None

    def set(self, key: str, value: str, expire: Optional[int] = None) -> bool:
        """Set value in Redis with optional expiration (seconds)."""
        if not self.client:
            return False
        try:
            if expire:
                return self.client.setex(key, expire, value)
            else:
                return self.client.set(key, value)
        except Exception as e:
            print(f"Redis SET error: {e}")
            return False

    def delete(self, key: str) -> bool:
        """Delete key from Redis."""
        if not self.client:
            return False
        try:
            return bool(self.client.delete(key))
        except Exception as e:
            print(f"Redis DELETE error: {e}")
            return False

    def exists(self, key: str) -> bool:
        """Check if key exists in Redis."""
        if not self.client:
            return False
        try:
            return bool(self.client.exists(key))
        except Exception as e:
            print(f"Redis EXISTS error: {e}")
            return False

    def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """Increment counter in Redis."""
        if not self.client:
            return None
        try:
            return self.client.incrby(key, amount)
        except Exception as e:
            print(f"Redis INCREMENT error: {e}")
            return None

    def expire(self, key: str, seconds: int) -> bool:
        """Set expiration on key."""
        if not self.client:
            return False
        try:
            return bool(self.client.expire(key, seconds))
        except Exception as e:
            print(f"Redis EXPIRE error: {e}")
            return False


# Global Redis instance
redis_service = RedisService()
