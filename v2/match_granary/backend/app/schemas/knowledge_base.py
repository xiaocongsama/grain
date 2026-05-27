from pydantic import BaseModel, Field
from typing import Dict, List, Optional


class KnowledgeItem(BaseModel):
    id: str
    title: str
    text: str
    type: str
    source: str
    cause: Optional[str] = None
    solution: Optional[str] = None
    created_at: Optional[str] = None
    score: Optional[float] = None


class KnowledgeCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    text: str = Field(..., min_length=1, max_length=2000)
    type: str = Field(default="general", min_length=1, max_length=50)
    source: str = Field(default="manual", min_length=1, max_length=50)


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    limit: int = Field(default=10, ge=1, le=50)


class KnowledgeStats(BaseModel):
    collection_name: str
    total: int
    sources: Dict[str, int]
    types: Dict[str, int]


class KnowledgeSearchResponse(BaseModel):
    items: List[KnowledgeItem]
