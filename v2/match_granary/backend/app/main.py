import logging
import asyncio
from contextlib import asynccontextmanager
from typing import Callable

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import inspect, text

from app.api.v1.api import api_router
from app.core.config import settings

logger = logging.getLogger("uvicorn.error")


async def ensure_runtime_schema(engine) -> None:
    """对已有库做轻量补丁，避免旧 SQLite 库因缺列报错。"""
    async with engine.begin() as conn:
        columns = await conn.run_sync(
            lambda sync_conn: {
                column["name"]
                for column in inspect(sync_conn).get_columns("alert")
            }
            if inspect(sync_conn).has_table("alert")
            else set()
        )
        if "cause" not in columns:
            await conn.execute(text("ALTER TABLE alert ADD COLUMN cause VARCHAR(255)"))
        if "solution" not in columns:
            await conn.execute(text("ALTER TABLE alert ADD COLUMN solution VARCHAR(255)"))


async def seed_qdrant_knowledge() -> None:
    from app.agent.safety_and_knowledge import AISafetyKnowledgeGuard

    guard = AISafetyKnowledgeGuard()
    ok, message = guard.seed_default_knowledge()
    if ok:
        logger.info("Qdrant 默认知识初始化完成: %s", message)
    else:
        logger.warning("Qdrant 默认知识初始化跳过: %s", message)


async def agent_background_task():
    """AI 智能体后台任务：每隔 30 秒轮询所有仓位数据并进行决策"""
    from app.db.session import async_session
    from app.db.models import Bin, EnvData
    from app.agent.engine import ReActEngine
    from sqlalchemy import select
    import asyncio

    print("\n" + "*"*40)
    print("AI 智能体后台巡检引擎已启动")
    print("巡检周期: 30s")
    print("*"*40 + "\n")

    while True:
        try:
            async with async_session() as session:
                # 获取所有激活的仓位
                result = await session.execute(select(Bin))
                bins = result.scalars().all()
                
                for b in bins:
                    # 获取该仓位最新的环境数据
                    env_result = await session.execute(
                        select(EnvData)
                        .where(EnvData.bin_id == b.id)
                        .order_by(EnvData.timestamp.desc())
                        .limit(1)
                    )
                    latest_env = env_result.scalar_one_or_none()
                    
                    if latest_env:
                        env_data = {
                            "temp": latest_env.temperature,
                            "humi": latest_env.humidity
                        }
                        # 运行智能体决策
                        engine = ReActEngine(b.id, session)
                        await engine.run(env_data)
            
            await asyncio.sleep(30)
        except asyncio.CancelledError:
            logger.info("AI Agent background task cancelled")
            raise
        except Exception as e:
            logger.error(f"AI Agent background task error: {e}")
            await asyncio.sleep(10)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # 为已存在的 sqlite 库补齐新建表（不删数据）
    from app.db import models as _db_models  # noqa: F401
    from app.db.models import Base
    from app.db.session import engine

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await ensure_runtime_schema(engine)
    await seed_qdrant_knowledge()

    # 启动后台任务
    bg_task = asyncio.create_task(agent_background_task())

    mqtt_shutdown: Callable[[], None] | None = None
    if settings.MQTT_ENABLED:
        from app.services.mqtt_ingest import start_mqtt_ingest
        mqtt_shutdown = start_mqtt_ingest(asyncio.get_running_loop())
        logger.info("MQTT ingest thread started")
    
    yield
    
    print("正在关闭后台任务...")
    bg_task.cancel()
    try:
        await asyncio.wait_for(bg_task, timeout=2.0)
    except asyncio.CancelledError:
        pass
    except asyncio.TimeoutError:
        logger.warning("AI Agent background task shutdown timeout, force continue")
        
    if mqtt_shutdown is not None:
        try:
            await asyncio.wait_for(asyncio.to_thread(mqtt_shutdown), timeout=2.0)
        except asyncio.TimeoutError:
            logger.warning("MQTT shutdown timeout, force continue")

    await engine.dispose()
        
    print("系统已安全关闭")
    logger.info("Application shutdown complete")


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
