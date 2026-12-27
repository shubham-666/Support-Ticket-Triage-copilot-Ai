from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field

from app.schemas.agent import TicketCategory, TicketPriority


class TicketCreate(BaseModel):
    customer_name: str = Field(..., min_length=2, max_length=120)
    customer_email: EmailStr
    subject: str = Field(..., min_length=3, max_length=255)
    message: str = Field(..., min_length=10, max_length=5000)
    auto_triage: bool = True


class TicketUpdate(BaseModel):
    status: Optional[str] = None
    priority: Optional[TicketPriority] = None
    category: Optional[TicketCategory] = None
    escalated: Optional[bool] = None
    internal_notes: Optional[str] = None


class ApprovalActionRequest(BaseModel):
    reviewer_name: str = Field(default="Support Agent", min_length=2, max_length=120)
    action: str = Field(..., pattern="^(approve|reject|edit|escalate|override_priority|override_category|add_note)$")
    edited_reply: Optional[str] = None
    priority: Optional[TicketPriority] = None
    category: Optional[TicketCategory] = None
    notes: str = Field(default="", max_length=2000)


class TicketAnalysisOut(BaseModel):
    id: int
    ticket_id: int
    actual_issue: str
    entities: Dict[str, List[str]]
    missing_info: List[str]
    predicted_category: str
    predicted_priority: str
    sentiment: str
    sentiment_score: float
    confidence_score: float
    low_confidence_flag: bool
    prompt_injection_detected: bool
    injection_details: str
    escalation_recommended: bool
    escalation_reason: str
    ai_mode: str
    model_used: str
    processing_time_ms: float
    status: str
    created_at: datetime


class GeneratedResponseOut(BaseModel):
    id: int
    ticket_id: int
    draft_reply: str
    edited_reply: Optional[str]
    final_reply: Optional[str]
    grounding_score: float
    grounded_sources: List[Dict[str, Any]]
    unsupported_claims: List[str]
    validation_passed: bool
    validation_notes: str
    approval_status: str
    created_at: datetime
    updated_at: datetime


class ApprovalHistoryOut(BaseModel):
    id: int
    ticket_id: int
    reviewer_name: str
    action: str
    previous_value: str
    new_value: str
    notes: str
    created_at: datetime


class AgentExecutionLogOut(BaseModel):
    id: int
    ticket_id: int
    agent_name: str
    step_order: int
    status: str
    input_summary: Dict[str, Any]
    output_summary: Dict[str, Any]
    tool_calls: List[Dict[str, Any]]
    duration_ms: float
    error_message: str
    created_at: datetime


class TicketSummaryOut(BaseModel):
    id: int
    ticket_code: str
    customer_name: str
    customer_email: str
    subject: str
    message: str
    status: str
    priority: str
    category: str
    escalated: bool
    internal_notes: str
    created_at: datetime
    updated_at: datetime
    latest_confidence: Optional[float] = None
    latest_sentiment: Optional[str] = None
    approval_status: Optional[str] = None


class TicketDetailOut(TicketSummaryOut):
    analysis: Optional[TicketAnalysisOut] = None
    response: Optional[GeneratedResponseOut] = None
    approvals: List[ApprovalHistoryOut] = Field(default_factory=list)
    execution_logs: List[AgentExecutionLogOut] = Field(default_factory=list)
