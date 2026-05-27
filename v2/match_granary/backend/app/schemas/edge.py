from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class SensorReading(BaseModel):
    sensor_id: int
    temperature: Optional[float] = None
    humidity: Optional[float] = None
    co2_ppm: Optional[float] = None
    ph3_ppm: Optional[float] = None

class EdgeReport(BaseModel):
    bin_id: int
    readings: List[SensorReading]
    pest_prob_24h: Optional[float] = None
    pest_prob_72h: Optional[float] = None
    mold_risk: Optional[str] = None
