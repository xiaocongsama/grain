from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import alerts, knowledge, ops_view, rag, security
from app.services.neo4j_store import ensure_schema, upsert_server

app = FastAPI(title="云网智能运维中枢", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ops_view.router, prefix="/api")
app.include_router(alerts.router, prefix="/api")
app.include_router(rag.router, prefix="/api")
app.include_router(knowledge.router, prefix="/api")
app.include_router(security.router, prefix="/api")


@app.on_event("startup")
def _startup() -> None:
    try:
        ensure_schema()
        for sid, name, rack in [
            ("gw-5g-01", "5G 汇聚网关 A", "RACK-A1"),
            ("srv-compute-11", "计算节点 11", "RACK-B2"),
            ("srv-compute-12", "计算节点 12", "RACK-B2"),
            ("srv-storage-03", "分布式存储 03", "RACK-C1"),
        ]:
            upsert_server(sid, name, rack, role="production")
    except Exception as e:
        import logging

        logging.getLogger("uvicorn.error").warning("Neo4j 未就绪，拓扑种子跳过：%s", e)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
