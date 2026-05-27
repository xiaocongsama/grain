from datetime import datetime
from typing import Any, Dict, Optional

from pydantic import BaseModel, Field


class MqttTelemetryOut(BaseModel):
    id: int
    received_at: datetime
    driver_id: str
    network_type: Optional[str] = None
    topic: Optional[str] = None
    payload: Dict[str, Any]

    class Config:
        from_attributes = True


class MqttTelemetryList(BaseModel):
    total_returned: int = Field(description="本页条数")
    items: list[MqttTelemetryOut]
