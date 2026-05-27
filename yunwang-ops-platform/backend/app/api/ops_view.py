from __future__ import annotations

from fastapi import APIRouter

from app.services import neo4j_store

router = APIRouter(tags=["topology"])


@router.get("/servers")
def servers() -> dict:
    return {"items": neo4j_store.list_servers()}
