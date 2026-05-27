from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from app.db.session import get_db
from app.db.models import Alert
from app.schemas.alert import AlertSchema, AlertHandle
from datetime import datetime

router = APIRouter()

@router.get("/list", response_model=List[AlertSchema])
async def list_alerts(status: Optional[str] = None, db: AsyncSession = Depends(get_db)):
    query = select(Alert).order_by(Alert.created_at.desc())
    if status:
        query = query.where(Alert.status == status)
    result = await db.execute(query)
    return result.scalars().all()

@router.post("/{alert_id}/handle", response_model=AlertSchema)
async def handle_alert(alert_id: int, handle: AlertHandle, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Alert).where(Alert.id == alert_id))
    alert = result.scalars().first()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    
    alert.status = handle.status
    alert.handled_at = datetime.utcnow()
    await db.commit()
    await db.refresh(alert)
    return alert

from typing import Optional
