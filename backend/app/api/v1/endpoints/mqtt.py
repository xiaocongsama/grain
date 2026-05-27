from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.db.models import MqttTelemetry
from app.schemas.mqtt import MqttTelemetryList, MqttTelemetryOut

router = APIRouter()


@router.get("/telemetry", response_model=MqttTelemetryList)
async def list_mqtt_telemetry(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
    driver_id: str | None = None,
    db: AsyncSession = Depends(get_db),
):
    base = select(MqttTelemetry)
    if driver_id:
        base = base.where(MqttTelemetry.driver_id == driver_id)
    base = base.order_by(MqttTelemetry.received_at.desc()).offset(skip).limit(limit)
    rows = (await db.execute(base)).scalars().all()
    return MqttTelemetryList(
        total_returned=len(rows),
        items=[MqttTelemetryOut.model_validate(r) for r in rows],
    )
