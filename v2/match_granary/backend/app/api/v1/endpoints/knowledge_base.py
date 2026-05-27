from fastapi import APIRouter, HTTPException, Query

from app.agent.safety_and_knowledge import AISafetyKnowledgeGuard
from app.schemas.knowledge_base import (
    KnowledgeCreate,
    KnowledgeItem,
    KnowledgeSearchRequest,
    KnowledgeSearchResponse,
    KnowledgeStats,
)

router = APIRouter()
guard = AISafetyKnowledgeGuard()


@router.get("/stats", response_model=KnowledgeStats)
async def get_knowledge_stats():
    return guard.get_collection_overview()


@router.get("/entries", response_model=list[KnowledgeItem])
async def list_knowledge_entries(limit: int = Query(default=100, ge=1, le=500)):
    ok, items = guard.list_knowledge(limit=limit)
    if not ok:
        raise HTTPException(status_code=503, detail="Qdrant 暂不可用")
    return items


@router.post("/entries", response_model=KnowledgeItem)
async def create_knowledge_entry(payload: KnowledgeCreate):
    ok, result = guard.upsert_manual_knowledge(
        title=payload.title,
        text=payload.text,
        knowledge_type=payload.type,
        source=payload.source,
    )
    if not ok:
        raise HTTPException(status_code=500, detail=result)

    _, items = guard.list_knowledge(limit=200)
    created = next((item for item in items if item["id"] == result), None)
    if not created:
        created = {
            "id": result,
            "title": payload.title,
            "text": payload.text,
            "type": payload.type,
            "source": payload.source,
            "cause": None,
            "solution": None,
            "created_at": None,
            "score": None,
        }
    return created


@router.delete("/entries/{point_id}")
async def delete_knowledge_entry(point_id: str):
    ok, message = guard.delete_knowledge(point_id)
    if not ok:
        raise HTTPException(status_code=500, detail=message)
    return {"message": message}


@router.post("/search", response_model=KnowledgeSearchResponse)
async def search_knowledge_entries(payload: KnowledgeSearchRequest):
    ok, items = guard.search_knowledge(payload.query, limit=payload.limit)
    if not ok:
        raise HTTPException(status_code=503, detail="知识搜索失败，请检查 Qdrant 或百炼配置")
    return {"items": items}
