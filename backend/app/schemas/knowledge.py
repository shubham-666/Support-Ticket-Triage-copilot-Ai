from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class KnowledgeDocCreate(BaseModel):
    doc_code: str = Field(..., min_length=2, max_length=40)
    title: str = Field(..., min_length=3, max_length=200)
    category: str = Field(..., min_length=2, max_length=60)
    content: str = Field(..., min_length=10)
    tags: List[str] = Field(default_factory=list)
    is_policy: bool = False
    source_url: str = ""


class KnowledgeDocOut(BaseModel):
    id: int
    doc_code: str
    title: str
    category: str
    content: str
    tags: List[str]
    is_policy: bool
    source_url: str
    created_at: datetime
    updated_at: datetime


class KnowledgeSearchRequest(BaseModel):
    query: str = Field(..., min_length=2, max_length=500)
    category: Optional[str] = None
    top_k: int = Field(default=3, ge=1, le=10)
