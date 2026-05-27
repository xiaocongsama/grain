from __future__ import annotations

from pydantic import BaseModel, Field

from fastapi import APIRouter

from app.services import rag_service
from app.services.prompt_guard import ensure_user_prompt_safe

router = APIRouter(tags=["knowledge"])


class DepositBody(BaseModel):
    server_id: str = Field(..., min_length=1)
    symptom_text: str = Field(..., min_length=2)
    root_cause: str = Field(..., min_length=1)
    solution: str = Field(..., min_length=1)
    tags: list[str] | None = None


@router.post("/knowledge/deposit")
def deposit(body: DepositBody) -> dict:
    combined = (
        f"现象：{body.symptom_text}\n根因：{body.root_cause}\n解决方案：{body.solution}"
    )
    ensure_user_prompt_safe(combined, field_label="入库文本")
    return rag_service.deposit_fault(
        server_id=body.server_id,
        symptom_text=body.symptom_text,
        root_cause=body.root_cause,
        solution=body.solution,
        tags=body.tags,
    )
