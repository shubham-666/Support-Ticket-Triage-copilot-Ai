from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field

TicketCategory = Literal[
    "Technical Issue",
    "Billing",
    "Account Access",
    "Refund",
    "General Inquiry",
    "Other",
]

TicketPriority = Literal["Low", "Medium", "High", "Critical"]

SentimentLabel = Literal["Positive", "Neutral", "Frustrated", "Angry", "Urgent"]


class ToolCallTrace(BaseModel):
    tool_name: str
    arguments: Dict[str, Any] = Field(default_factory=dict)
    result_summary: Dict[str, Any] = Field(default_factory=dict)
    success: bool = True
    error: Optional[str] = None
    duration_ms: float = 0.0


class Agent1UnderstandingOutput(BaseModel):
    actual_issue: str
    entities: Dict[str, List[str]] = Field(default_factory=dict)
    missing_information: List[str] = Field(default_factory=list)
    prompt_injection_detected: bool = False
    injection_details: str = ""
    confidence: float = Field(ge=0.0, le=1.0, default=0.85)


class Agent2ClassificationOutput(BaseModel):
    category: TicketCategory
    priority: TicketPriority
    sentiment: SentimentLabel
    sentiment_score: float = Field(ge=-1.0, le=1.0, default=0.0)
    confidence_score: float = Field(ge=0.0, le=1.0, default=0.85)
    reasoning: str = ""


class RetrievedKnowledgeSource(BaseModel):
    doc_code: str
    title: str
    category: str
    is_policy: bool
    relevance_score: float
    snippet: str
    source_url: str = ""


class Agent3KnowledgeOutput(BaseModel):
    query_used: str
    sources: List[RetrievedKnowledgeSource] = Field(default_factory=list)
    policy_constraints: List[str] = Field(default_factory=list)
    knowledge_found: bool = True


class Agent4ResponseOutput(BaseModel):
    draft_reply: str
    used_sources: List[str] = Field(default_factory=list)
    asks_for_missing_info: bool = False
    tone: str = "empathetic_professional"


class Agent5QualityOutput(BaseModel):
    validation_passed: bool
    grounding_score: float = Field(ge=0.0, le=1.0)
    unsupported_claims: List[str] = Field(default_factory=list)
    escalation_recommended: bool = False
    escalation_reason: str = ""
    low_confidence_flag: bool = False
    validation_notes: str = ""


class AgentStepRecord(BaseModel):
    agent_name: str
    step_order: int
    status: str = "completed"
    input_summary: Dict[str, Any] = Field(default_factory=dict)
    output_summary: Dict[str, Any] = Field(default_factory=dict)
    tool_calls: List[ToolCallTrace] = Field(default_factory=list)
    duration_ms: float = 0.0
    error_message: str = ""


class WorkflowState(BaseModel):
    ticket_id: int
    ticket_code: str
    customer_name: str
    customer_email: str
    subject: str
    message: str
    ai_mode: str = "mock"
    model_used: str = "mock-deterministic"
    current_stage: str = "init"
    understanding: Optional[Agent1UnderstandingOutput] = None
    classification: Optional[Agent2ClassificationOutput] = None
    knowledge: Optional[Agent3KnowledgeOutput] = None
    response: Optional[Agent4ResponseOutput] = None
    quality: Optional[Agent5QualityOutput] = None
    step_records: List[AgentStepRecord] = Field(default_factory=list)
    total_duration_ms: float = 0.0
