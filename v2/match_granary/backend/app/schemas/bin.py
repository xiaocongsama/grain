from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class BinGrainSchema(BaseModel):
    batch_id: str
    grain_type: str
    weight: float
    inbound_date: datetime

class SensorSchema(BaseModel):
    id: int
    type: str
    position: str
    model: str
    status: str

class DeviceSchema(BaseModel):
    id: int
    type: str
    model: str
    protocol: str
    status: str

class BinDetail(BaseModel):
    id: int
    warehouse_id: int
    name: str
    type: str
    capacity: float
    status: str
    grain_info: Optional[BinGrainSchema] = None
    sensors: List[SensorSchema] = []
    devices: List[DeviceSchema] = []

    class Config:
        from_attributes = True

class WarehouseList(BaseModel):
    id: int
    name: str
    location: str
    capacity: float

    class Config:
        from_attributes = True


class BinLiveMetrics(BaseModel):
    """某仓位最新一条环境 / 气体时序（由 MQTT 映射写入或 edge 上报）。"""

    bin_id: int
    warehouse_id: int
    temperature: float | None = None
    humidity: float | None = None
    co2_ppm: float | None = None
    ph3_ppm: float | None = None
    updated_at: datetime | None = None
