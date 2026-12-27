from datetime import datetime
from typing import Any, Dict, List
from pydantic import BaseModel


class EvaluationRunRequest(BaseModel):
    limit: int = 30
    dataset_name: str = "synthetic_tickets_v1"


class EvaluationResultOut(BaseModel):
    id: int
    run_id: str
    total_cases: int
    ticket_classification_accuracy: float
    priority_classification_accuracy: float
    sentiment_detection_accuracy: float
    response_quality_score: float
    knowledge_grounding_rate: float
    escalation_precision: float
    escalation_recall: float
    escalation_f1: float
    avg_processing_time_ms: float
    ai_mode: str
    model_used: str
    per_case_results: List[Dict[str, Any]]
    created_at: datetime


class DashboardStatsOut(BaseModel):
    total_tickets: int
    open_tickets: int
    high_priority_tickets: int
    resolved_tickets: int
    escalated_tickets: int
    pending_approval_tickets: int
    category_distribution: Dict[str, int]
    priority_distribution: Dict[str, int]
    sentiment_distribution: Dict[str, int]
    avg_confidence: float
    avg_grounding_score: float
    avg_processing_time_ms: float
    ai_mode: str
    model_used: str
    recent_tickets: List[Dict[str, Any]]


class RuntimeSettingsOut(BaseModel):
    ai_mode: str
    effective_ai_mode: str
    openai_model: str
    openai_key_configured: bool
    confidence_threshold: float
    ai_timeout_seconds: int
    ai_max_retries: int


class RuntimeSettingsUpdate(BaseModel):
    ai_mode: str | None = None
    openai_model: str | None = None
    confidence_threshold: float | None = None
