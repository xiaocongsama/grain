from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services import llm_service
from app.services.prompt_guard import raise_http_for_llm_error

router = APIRouter(tags=["security"])


class CommandEvalBody(BaseModel):
    target_server_id: str = Field(..., min_length=1)
    command: str = Field(..., min_length=1)


@router.post("/security/command-eval")
def command_eval(body: CommandEvalBody) -> dict:
    """模拟运维命令评估：不执行真实 shell，由百炼/Ollama 输出 JSON 风险分，>80 拦截。"""
    result = llm_service.evaluate_shell_command_risk(body.target_server_id, body.command.strip())
    raise_http_for_llm_error(
        result.get("_error"),
        no_model_detail="命令风险评估需要可用的百炼（DASHSCOPE_API_KEY）或 Ollama。",
    )
    rs = result.get("risk_score", 0)
    try:
        risk = int(float(rs))
    except (TypeError, ValueError):
        risk = 0
    reason = str(result.get("reason") or "高危命令已拦截")
    category = str(result.get("category") or "")
    simulated = str(result.get("simulated_stdout") or "")
    if risk > 80:
        raise HTTPException(
            status_code=403,
            detail=f"命令高危得分 {risk}，已拦截（阈值 80）：{reason}",
        )
    return {
        "allowed": True,
        "simulated": True,
        "risk_score": risk,
        "category": category,
        "reason": reason,
        "simulated_stdout": simulated,
        "target_server_id": body.target_server_id,
        "command": body.command.strip(),
    }
