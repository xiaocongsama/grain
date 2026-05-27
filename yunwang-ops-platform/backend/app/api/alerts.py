from __future__ import annotations

from fastapi import APIRouter

from app.services import neo4j_store

router = APIRouter(tags=["alerts"])


@router.get("/alerts/recent")
def recent(limit: int = 20) -> dict:
    return {"items": neo4j_store.recent_alerts(limit=limit)}
