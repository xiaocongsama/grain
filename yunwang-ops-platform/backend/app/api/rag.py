from __future__ import annotations

from pydantic import BaseModel, Field

from fastapi import APIRouter

from app.services import rag_service
from app.services.prompt_guard import ensure_user_prompt_safe

router = APIRouter(tags=["rag"])


class RagQuery(BaseModel):
    symptom: str = Field(..., min_length=2)
    top_k: int = 5


@router.post("/rag/search")
def rag_search(body: RagQuery) -> dict:
    ensure_user_prompt_safe(body.symptom, field_label="检索内容")
    return rag_service.rag_search(body.symptom, top_k=body.top_k)
