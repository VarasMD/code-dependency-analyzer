import time
from fastapi import Request, HTTPException, status
import redis
from app.core.config import get_settings

settings = get_settings()
# Use a separate connection or the same pool. 
# For dependency simplicity, we create a new sync connection or reuse one.
# ideally reuse.
r = redis.from_url(settings.REDIS_URL, decode_responses=True)

class RateLimiter:
    def __init__(self, times: int = 60, seconds: int = 60):
        self.times = times
        self.seconds = seconds

    async def __call__(self, request: Request):
        client_ip = request.client.host
        # Simple window based on current minute (or second bucket)
        # Sliding window is better but fixed window is simpler for MVP "basic" requirement
        current_time = int(time.time())
        window = current_time // self.seconds
        key = f"rate_limit:{client_ip}:{window}"
        
        current_requests = r.incr(key)
        if current_requests == 1:
            r.expire(key, self.seconds)
            
        if current_requests > self.times:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many requests"
            )

rate_limiter = RateLimiter(times=100, seconds=60) # 100 reqs / min
