import hashlib
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.db.session import get_db
from app.db.models import GrainBatch, BatchEvent, EnvData, BinGrain

router = APIRouter()


def _serialize_batch(b):
    return {
        "id": b.id,
        "grain_type": b.grain_type,
        "origin": b.origin,
        "harvest_date": b.harvest_date.isoformat() if b.harvest_date else None,
        "variety": b.variety,
        "weight": b.weight,
    }


def _serialize_env(e):
    return {
        "time": e.timestamp.isoformat() if e.timestamp else None,
        "t": round(float(e.temperature), 2) if e.temperature is not None else None,
        "h": round(float(e.humidity), 2) if e.humidity is not None else None,
    }


def _serialize_event(ev):
    return {
        "id": ev.id,
        "event_type": ev.event_type,
        "timestamp": ev.timestamp.isoformat() if ev.timestamp else None,
        "event_data_json": ev.event_data_json,
    }


def _compute_status(has_env: bool, has_events: bool) -> str:
    return "verified" if (has_env and has_events) else "partial"


def _compute_blockchain_tx(batch_id: str, event_count: int) -> str:
    raw = f"{batch_id}|{event_count}"
    return "0x" + hashlib.sha256(raw.encode()).hexdigest()[:16]


@router.get("/list")
async def list_all_batches(db: AsyncSession = Depends(get_db)):
    """获取所有粮食批次列表"""
    result = await db.execute(select(GrainBatch).order_by(GrainBatch.id.desc()))
    batches = result.scalars().all()
    return [_serialize_batch(b) for b in batches]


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
        "batch": _serialize_batch(batch),
        "environment_snapshot": [_serialize_env(e) for e in env_history],
        "events": [_serialize_event(ev) for ev in events],
        "status": _compute_status(bool(env_history), bool(events)),
        "blockchain_tx": _compute_blockchain_tx(batch.id, len(events)),
    }
