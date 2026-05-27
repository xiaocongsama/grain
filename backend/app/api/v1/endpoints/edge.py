from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.session import get_db
from app.db.models import EnvData, GasData, Alert
from app.schemas.edge import EdgeReport
from datetime import datetime
from app.agent.engine import ReActEngine

router = APIRouter()

@router.post("/report")
async def report_data(
    report: EdgeReport, 
    db: AsyncSession = Depends(get_db)
):
    # 1. Save Environment and Gas Data
    avg_temp = 0
    avg_humi = 0
    temp_count = 0
    for reading in report.readings:
        if reading.temperature is not None:
            avg_temp += reading.temperature
            temp_count += 1
        if reading.humidity is not None:
            avg_humi += reading.humidity
        
        if reading.temperature is not None or reading.humidity is not None:
            env = EnvData(
                bin_id=report.bin_id,
                sensor_id=reading.sensor_id,
                temperature=reading.temperature,
                humidity=reading.humidity,
                timestamp=datetime.utcnow()
            )
            db.add(env)
        
        if reading.co2_ppm is not None or reading.ph3_ppm is not None:
            gas = GasData(
                bin_id=report.bin_id,
                sensor_id=reading.sensor_id,
                co2_ppm=reading.co2_ppm,
                ph3_ppm=reading.ph3_ppm,
                timestamp=datetime.utcnow()
            )
            db.add(gas)

    # 2. Check for immediate alerts (Threshold Detection)
    # This is a simplified threshold detection
    for reading in report.readings:
        if reading.temperature and reading.temperature > 28.0:
            alert = Alert(
                bin_id=report.bin_id,
                type="temperature_abnormal",
                level="critical",
                content=f"Temperature too high: {reading.temperature}C",
                source="edge_threshold",
                status="active"
            )
            db.add(alert)

    await db.commit()

    # 3. Trigger AI Agent (synchronously for demonstration)
    if temp_count > 0:
        engine = ReActEngine(report.bin_id, db)
        await engine.run({
            "avg_temp": avg_temp / temp_count,
            "avg_humi": avg_humi / temp_count
        })

    return {"status": "success", "message": "Data reported and processed by AI Agent"}
