from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class AlertSchema(BaseModel):
    id: int
    bin_id: int
    type: str
    level: str
    content: str
    source: str
    status: str
    created_at: datetime
    handled_at: Optional[datetime] = None
    cause: Optional[str] = None
    solution: Optional[str] = None

    class Config:
        from_attributes = True

class AlertResolve(BaseModel):
    cause: str
    solution: str
