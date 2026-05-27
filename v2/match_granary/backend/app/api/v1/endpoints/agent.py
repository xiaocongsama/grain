from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from app.db.session import get_db
from app.db.models import AgentDecision
from app.schemas.agent import AgentDecisionSchema, AgentChatRequest, AgentChatResponse

from app.agent.engine import ReActEngine
from app.agent.safety_and_knowledge import AISafetyKnowledgeGuard
import dashscope
from app.core.config import settings

router = APIRouter()
guard = AISafetyKnowledgeGuard()

@router.post("/chat", response_model=AgentChatResponse)
async def agent_chat(request: AgentChatRequest):
    """AI 智能体问答测试接口"""
    # 1. RAG 检索
    ref = guard.rag_knowledge_retrieval(request.query)
    
    # 2. 调用百炼大模型
    dashscope.api_key = settings.DASHSCOPE_API_KEY
    prompt = f"你是一个智能粮仓助手。基于以下参考知识回答用户问题：\n参考知识：{ref}\n用户问题：{request.query}"
    
    try:
        from dashscope import Generation
        resp = Generation.call(
            model="qwen-turbo",
            prompt=prompt
        )
        if resp.status_code == 200:
            answer = resp.output.text
            return {
                "answer": answer,
                "references": [ref]
            }
        else:
            return {
                "answer": f"AI 调用失败: {resp.message}",
                "references": [ref]
            }
    except Exception as e:
        return {
            "answer": f"系统错误: {str(e)}",
            "references": [ref]
        }

@router.get("/capabilities")
async def get_agent_capabilities():
    """获取智能体挂载的核心能力"""
    # 临时创建一个 engine 实例来获取能力定义
    engine = ReActEngine(0, None)
    return engine.get_capabilities()

@router.get("/decisions/latest", response_model=List[AgentDecisionSchema])
async def list_latest_decisions(limit: int = 10, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AgentDecision).order_by(AgentDecision.decision_time.desc()).limit(limit)
    )
    return result.scalars().all()

@router.get("/decisions/{decision_id}", response_model=AgentDecisionSchema)
async def get_decision(decision_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AgentDecision).where(AgentDecision.id == decision_id)
    )
    decision = result.scalars().first()
    if not decision:
        raise HTTPException(status_code=404, detail="Decision not found")
    return decision
