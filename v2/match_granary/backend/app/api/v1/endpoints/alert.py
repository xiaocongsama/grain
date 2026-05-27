from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from app.db.session import get_db
from app.db.models import Alert
from app.schemas.alert import AlertSchema, AlertResolve
from app.agent.safety_and_knowledge import AISafetyKnowledgeGuard
from datetime import datetime

router = APIRouter()
guard = AISafetyKnowledgeGuard()

@router.get("/list", response_model=List[AlertSchema])
async def list_alerts(status: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    query = select(Alert).order_by(Alert.created_at.desc())
    if status:
        query = query.where(Alert.status == status)
    result = await db.execute(query)
    return result.scalars().all()

@router.post("/{alert_id}/resolve", response_model=AlertSchema)
async def resolve_alert(alert_id: int, resolution: AlertResolve, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalars().first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    if alert.status == "handled":
        return alert

    alert.status = "handled"
    alert.handled_at = datetime.utcnow()
    alert.cause = resolution.cause
    alert.solution = resolution.solution

    injected, message = guard.inject_knowledge(
        alert.type,
        resolution.cause,
        resolution.solution,
    )
    if not injected:
        alert.solution = f"{resolution.solution}\n\n[知识库同步状态] {message}"

    await db.commit()
    await db.refresh(alert)
    return alert

@router.get("/{alert_id}/resolution", response_model=AlertSchema)
async def get_resolution(alert_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalars().first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert
