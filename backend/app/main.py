import logging
from contextlib import asynccontextmanager
from typing import Callable

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.api import api_router
from app.core.config import settings

logger = logging.getLogger("uvicorn.error")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 为已存在的 sqlite 库补齐新建表（不删数据）
    from app.db import models as _db_models  # noqa: F401 — 注册所有 ORM 表到 metadata
    from app.db.models import Base
    from app.db.session import engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    mqtt_shutdown: Callable[[], None] | None = None
    if settings.MQTT_ENABLED:
        import asyncio

        from app.services.mqtt_ingest import start_mqtt_ingest

        mqtt_shutdown = start_mqtt_ingest(asyncio.get_running_loop())
        logger.info("MQTT ingest thread started")
    yield
    if mqtt_shutdown is not None:
        mqtt_shutdown()
        logger.info("MQTT ingest stopped")


app = FastAPI(
    title=settings.PROJECT_NAME,
    description="粮食仓储智能感知与安全管控平台 API",
    version="1.0.0",
    openapi_url=f"{settings.API_V1_STR}/openapi.json",
    lifespan=lifespan,
)

# Set all CORS enabled origins
if settings.BACKEND_CORS_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[str(origin) for origin in settings.BACKEND_CORS_ORIGINS],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/")
async def root():
    return {"message": "Welcome to the Grain Granary Management Platform API"}
