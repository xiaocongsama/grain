from pydantic import BaseModel
from typing import List, Dict, Any, Optional
from datetime import datetime

class AgentDecisionSchema(BaseModel):
    id: int
    bin_id: int
    decision_time: datetime
    action_type: str
    plan_json: Dict[str, Any]
    confidence: float
    status: str
    reasoning_chain_json: List[Dict[str, Any]]

    class Config:
        from_attributes = True

class AgentChatRequest(BaseModel):
    query: str

class AgentChatResponse(BaseModel):
    answer: str
    references: List[str]
