from fastapi import APIRouter
from app.api.v1.endpoints import bin, edge, agent, alert, trace, mqtt, admin, knowledge_base

api_router = APIRouter()

api_router.include_router(admin.router, prefix="/admin", tags=["管理端 (粮库/仓位)"])
api_router.include_router(bin.router, tags=["仓位管理"])
api_router.include_router(edge.router, prefix="/edge", tags=["边缘模拟"])
api_router.include_router(mqtt.router, prefix="/mqtt", tags=["MQTT 遥测"])
api_router.include_router(agent.router, prefix="/agent", tags=["AI 智能体"])
api_router.include_router(alert.router, prefix="/alert", tags=["告警管理"])
api_router.include_router(trace.router, prefix="/trace", tags=["粮食溯源"])
api_router.include_router(knowledge_base.router, prefix="/knowledge-base", tags=["Qdrant 知识库"])
