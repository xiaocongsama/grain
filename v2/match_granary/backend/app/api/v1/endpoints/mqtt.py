import json
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.db.models import MqttTelemetry
from app.core.config import settings
from app.schemas.mqtt import MqttTelemetryList, MqttTelemetryOut

router = APIRouter()


def _driver_for_bin(bin_id: int) -> str | None:
    try:
        mapping = json.loads(settings.MQTT_DRIVER_BIN_MAP)
    except (json.JSONDecodeError, TypeError):
        return None
    for driver, bid in mapping.items():
        if int(bid) == bin_id:
            return driver
    return None


def _flatten_payload(payload: dict) -> list[dict]:
    rows: list[dict] = []

    for idx, s in enumerate(payload.get("temp_humidity", [])):
        rows.append({"category": "温湿度传感", "label": f"点位 {idx + 1}",
                     "temp": s.get("temp"), "humidity": s.get("humidity")})

    for idx, s in enumerate(payload.get("moisture_detector", [])):
        rows.append({"category": "水分检测", "label": f"探头 {idx + 1}",
                     "moisture": s.get("moisture"), "temp": s.get("temp")})

    for idx, v in enumerate(payload.get("co2", [])):
        rows.append({"category": "气体传感", "label": f"CO₂ #{idx + 1}",
                     "co2_ppm": v})

    for idx, v in enumerate(payload.get("ph3", [])):
        rows.append({"category": "气体传感", "label": f"PH₃ #{idx + 1}",
                     "ph3_ppm": v})

    for idx, v in enumerate(payload.get("o2", [])):
        rows.append({"category": "气体传感", "label": f"O₂ #{idx + 1}",
                     "o2_pct": v})

    for idx, s in enumerate(payload.get("pm", [])):
        rows.append({"category": "颗粒物", "label": f"PM #{idx + 1}",
                     "pm1_0": s.get("pm1_0"), "pm2_5": s.get("pm2_5"), "pm10": s.get("pm10")})

    for idx, s in enumerate(payload.get("temp_humidity_cable", [])):
        rows.append({"category": "测温电缆", "label": f"线缆 #{idx + 1}",
                     "t1": s.get("t1"), "t2": s.get("t2"), "t3": s.get("t3")})

    return rows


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


@router.get("/bin/{bin_id}/telemetry/latest")
async def get_bin_mqtt_latest(
    bin_id: int,
    db: AsyncSession = Depends(get_db),
    limit: int = Query(20, ge=1, le=100),
):
    driver_id = _driver_for_bin(bin_id)
    if driver_id is None:
        return {"error": f"未找到 bin_id={bin_id} 对应的 MQTT 设备映射", "rows": []}

    result = await db.execute(
        select(MqttTelemetry)
        .where(MqttTelemetry.driver_id == driver_id)
        .order_by(MqttTelemetry.received_at.desc())
        .limit(limit)
    )
    rows = result.scalars().all()

    latest_payload = rows[0].payload if rows else {}
    return {
        "bin_id": bin_id,
        "driver_id": driver_id,
        "received_at": rows[0].received_at.isoformat() if rows else None,
        "network_type": rows[0].network_type if rows else None,
        "total_records": len(rows),
        "history": [
            {
                "id": r.id,
                "received_at": r.received_at.isoformat() if r.received_at else None,
                "rows": _flatten_payload(r.payload),
            }
            for r in rows
        ],
        "rows": _flatten_payload(latest_payload),
    }
