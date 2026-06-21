from slowapi import Limiter
from slowapi.util import get_remote_address
from app.core.config import settings
import redis
from redis.exceptions import ConnectionError

def create_limiter():
    try:
        # Try to connect to Redis
        if settings.REDIS_URL:
            r = redis.from_url(settings.REDIS_URL)
            r.ping()  # Test connection
            return Limiter(
                key_func=get_remote_address,
                storage_uri=settings.REDIS_URL,
            )
    except (ConnectionError, Exception):
        pass
    
    # Fallback to memory storage
    return Limiter(
        key_func=get_remote_address,
        storage_uri="memory://",
    )

limiter = create_limiter()
