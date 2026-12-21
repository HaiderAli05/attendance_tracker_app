from fastapi import APIRouter, FastAPI
from app.core.config import settings
from app.routers.users import router as users_router
from app.routers.attendance import router as attendance_router
from app.routers.iclock import router as iclock_router


app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version="1.0.0",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url=f"{settings.API_V1_PREFIX}/docs",
    redoc_url=f"{settings.API_V1_PREFIX}/redoc",
)

@app.get("/")
async def root():
    return {"message": "Hello World"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}


# Setting a gloabal prefixes for all sub routers
api_router = APIRouter(prefix=settings.API_V1_PREFIX)
# adding the sub routers to the main router
api_router.include_router(users_router)
api_router.include_router(attendance_router)


# Mount the parent routers to the main app
app.include_router(iclock_router)
app.include_router(api_router)