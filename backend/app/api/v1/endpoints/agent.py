from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from app.db.session import get_db
from app.db.models import AgentDecision
from app.schemas.agent import AgentDecisionSchema

router = APIRouter()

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
