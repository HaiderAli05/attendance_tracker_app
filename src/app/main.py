import logging
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text

from src.app.core.config import settings
from src.app.core.database import engine
from src.app.core.security import require_admin
from src.app.core.errors import register_error_handlers
from src.app.core.middleware import BodyLimit, RateLimit, SecurityHeaders
from src.app.modules.attendance.routers import router as attendance_router
from src.app.modules.devices.routers import router as devices_router
from src.app.modules.iclock.routers import router as iclock_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()

def create_app() -> FastAPI:
    logging.basicConfig(level=settings.log_level,
                        format="%(asctime)s %(levelname)s %(name)s %(message)s")
    prefix = settings.API_V1_PREFIX
    docs = settings.enable_docs

    app = FastAPI(
        lifespan=lifespan,
        title=settings.PROJECT_NAME,
        description=settings.PROJECT_DESCRIPTION,
        version="1.0.0",
        openapi_url=f"{prefix}/openapi.json" if docs else None,
        docs_url=f"{prefix}/docs" if docs else None,
        redoc_url=f"{prefix}/redoc" if docs else None,
    )
    register_error_handlers(app)

    # The last one added runs first
    app.add_middleware(BodyLimit, max_bytes=settings.max_body_bytes)
    app.add_middleware(RateLimit, api_per_minute=settings.api_rate_per_minute,
                       device_per_minute=settings.device_rate_per_minute)
    app.add_middleware(
        SecurityHeaders,
        docs_paths=(f"{prefix}/docs", f"{prefix}/redoc") if docs else (),
    )

    @app.get("/")
    async def root():
        return {"message": "Hello World"}

    @app.get("/health")
    async def health_check():
        return {"status": "ok"}

    @app.get("/health/db")
    async def database_health():
        try:
            async with engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
        except Exception:
            logging.getLogger(__name__).exception("Database check failed")
            return JSONResponse({"status": "unavailable"}, status_code=503)
        return {"status": "ok"}
    
    api_router = APIRouter(prefix=prefix)
    api_router.include_router(attendance_router, dependencies=[Depends(require_admin)])
    api_router.include_router(devices_router)

    app.include_router(iclock_router)  # no /api/v1 prefix: the device expects /iclock
    app.include_router(api_router)
    return app


app = create_app()