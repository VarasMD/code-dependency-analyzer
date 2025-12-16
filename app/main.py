from fastapi import FastAPI
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

@app.get("/api/health")
def health_check():
    return {
        "status": "ok", 
        "project": settings.PROJECT_NAME,
        "version": "0.1.0"
    }

from app.api.routes import projects
from app.api.security import get_api_key
from app.core.ratelimit import rate_limiter
from fastapi import Depends

app.include_router(
    projects.router, 
    prefix=f"{settings.API_V1_STR}/projects", 
    tags=["projects"],
    dependencies=[Depends(get_api_key), Depends(rate_limiter)]
)
