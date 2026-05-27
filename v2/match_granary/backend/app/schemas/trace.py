from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

class GrainBatchSchema(BaseModel):
    id: str
    grain_type: str
    origin: str
    harvest_date: datetime
    variety: str
    weight: float

    class Config:
        from_attributes = True

class BatchEventSchema(BaseModel):
    id: int
    batch_id: str
    event_type: str
    event_data_json: Dict[str, Any]
    timestamp: datetime

    class Config:
        from_attributes = True

class TraceDetail(BaseModel):
    batch: GrainBatchSchema
    events: List[BatchEventSchema]
