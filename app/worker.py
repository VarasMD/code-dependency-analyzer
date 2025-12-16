import redis
from rq import Worker, Queue
from app.core.config import get_settings

settings = get_settings()

listen = ['default']

def start_worker():
    redis_url = settings.REDIS_URL
    conn = redis.from_url(redis_url)
    
    print(f"Worker connecting to Redis at {settings.REDIS_HOST}:{settings.REDIS_PORT}")
    
    # Create queues with explicit connection
    queues = [Queue(name, connection=conn) for name in listen]
    
    # Create worker with explicit connection
    worker = Worker(queues, connection=conn)
    worker.work()

if __name__ == '__main__':
    start_worker()
