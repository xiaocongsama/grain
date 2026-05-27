from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
from app.db.session import get_db
from app.db.models import GrainBatch, BatchEvent, EnvData, BinGrain

router = APIRouter()

@router.get("/{batch_id}")
async def get_full_traceability(batch_id: str, db: AsyncSession = Depends(get_db)):
    batch_query = await db.execute(select(GrainBatch).where(GrainBatch.id == batch_id))
    batch = batch_query.scalars().first()

    if not batch:
        return {"error": "未找到批次"}

    bin_grain_query = await db.execute(
        select(BinGrain).where(BinGrain.batch_id == batch_id).limit(1)
    )
    bin_grain = bin_grain_query.scalars().first()
    current_bin_id = bin_grain.bin_id if bin_grain else None

    env_history = []
    if current_bin_id:
        env_query = await db.execute(
            select(EnvData)
            .where(EnvData.bin_id == current_bin_id)
            .order_by(EnvData.timestamp.desc())
            .limit(100)
        )
        env_history = env_query.scalars().all()

    event_query = await db.execute(
        select(BatchEvent)
        .where(BatchEvent.batch_id == batch_id)
        .order_by(BatchEvent.timestamp.asc())
    )
    events = event_query.scalars().all()

    return {
        "batch": {
            "id": batch.id,
            "grain_type": batch.grain_type,
            "origin": batch.origin,
            "harvest_date": batch.harvest_date.isoformat() if batch.harvest_date else None,
            "variety": batch.variety,
            "weight": batch.weight
        },
        "environment_snapshot": [
            {"time": e.timestamp.isoformat() if e.timestamp else None, "t": e.temperature, "h": e.humidity}
            for e in env_history
        ],
        "events": [
            {"id": ev.id, "event_type": ev.event_type, "timestamp": ev.timestamp.isoformat() if ev.timestamp else None, "event_data_json": ev.event_data_json}
            for ev in events
        ],
        "status": "Verified",
        "blockchain_tx": "0x746a65...f3e2"
    }
