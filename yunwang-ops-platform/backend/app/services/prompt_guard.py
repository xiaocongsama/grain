from __future__ import annotations

from fastapi import HTTPException

from app.services import llm_service

_BAD_JSON_DETAIL = "安全模型返回格式异常，请重试。"

def raise_http_for_llm_error(err: str | None, *, no_model_detail: str) -> None:
    """llm_service 返回 `_error` 时统一转成 503，避免各处重复 if。"""
    if err == "no_model":
        raise HTTPException(status_code=503, detail=no_model_detail)
    if err == "bad_json":
        raise HTTPException(status_code=503, detail=_BAD_JSON_DETAIL)


def ensure_user_prompt_safe(text: str, *, field_label: str = "输入") -> None:
    """在将进入 LLM/图谱管线的用户文本前调用；不通过则抛出 HTTPException。"""
    if not (text or "").strip():
        return
    result = llm_service.guard_user_prompt(text.strip())
    raise_http_for_llm_error(
        result.get("_error"),
        no_model_detail="安全校验需要可用的百炼（DASHSCOPE_API_KEY）或 Ollama，请检查环境。",
    )
    safe = result.get("safe", True)
    risk = result.get("risk", 0)
    try:
        risk_i = int(float(risk))
    except (TypeError, ValueError):
        risk_i = 0
    reason = str(result.get("reason") or "疑似提示词注入或越狱尝试")
    if (not safe) or risk_i >= 80:
        raise HTTPException(
            status_code=400,
            detail=f"{field_label}未通过安全校验（防提示词注入）：{reason}",
        )
