from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import relationship

from app.database.session import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    ticket_code = Column(String(32), unique=True, index=True, nullable=False)
    customer_name = Column(String(120), nullable=False)
    customer_email = Column(String(160), nullable=False)
    subject = Column(String(255), nullable=False)
    message = Column(Text, nullable=False)
    status = Column(String(40), default="open", index=True, nullable=False)
    priority = Column(String(20), default="Medium", index=True, nullable=False)
    category = Column(String(60), default="General Inquiry", index=True, nullable=False)
    escalated = Column(Boolean, default=False, nullable=False)
    internal_notes = Column(Text, default="", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    analyses = relationship("TicketAnalysis", back_populates="ticket", cascade="all, delete-orphan")
    responses = relationship("GeneratedResponse", back_populates="ticket", cascade="all, delete-orphan")
    approvals = relationship("ApprovalHistory", back_populates="ticket", cascade="all, delete-orphan")
    execution_logs = relationship("AgentExecutionLog", back_populates="ticket", cascade="all, delete-orphan")


class TicketAnalysis(Base):
    __tablename__ = "ticket_analysis"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    actual_issue = Column(Text, nullable=False)
    entities_json = Column(Text, default="{}", nullable=False)
    missing_info_json = Column(Text, default="[]", nullable=False)
    predicted_category = Column(String(60), nullable=False)
    predicted_priority = Column(String(20), nullable=False)
    sentiment = Column(String(40), nullable=False)
    sentiment_score = Column(Float, default=0.0, nullable=False)
    confidence_score = Column(Float, default=0.0, nullable=False)
    low_confidence_flag = Column(Boolean, default=False, nullable=False)
    prompt_injection_detected = Column(Boolean, default=False, nullable=False)
    injection_details = Column(Text, default="", nullable=False)
    escalation_recommended = Column(Boolean, default=False, nullable=False)
    escalation_reason = Column(Text, default="", nullable=False)
    ai_mode = Column(String(20), default="mock", nullable=False)
    model_used = Column(String(80), default="mock-deterministic", nullable=False)
    processing_time_ms = Column(Float, default=0.0, nullable=False)
    status = Column(String(30), default="completed", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    ticket = relationship("Ticket", back_populates="analyses")


class GeneratedResponse(Base):
    __tablename__ = "generated_responses"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    draft_reply = Column(Text, nullable=False)
    edited_reply = Column(Text, nullable=True)
    final_reply = Column(Text, nullable=True)
    grounding_score = Column(Float, default=0.0, nullable=False)
    grounded_sources_json = Column(Text, default="[]", nullable=False)
    unsupported_claims_json = Column(Text, default="[]", nullable=False)
    validation_passed = Column(Boolean, default=True, nullable=False)
    validation_notes = Column(Text, default="", nullable=False)
    approval_status = Column(String(30), default="pending", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    ticket = relationship("Ticket", back_populates="responses")


class KnowledgeDocument(Base):
    __tablename__ = "knowledge_documents"

    id = Column(Integer, primary_key=True, index=True)
    doc_code = Column(String(40), unique=True, index=True, nullable=False)
    title = Column(String(200), nullable=False)
    category = Column(String(60), index=True, nullable=False)
    content = Column(Text, nullable=False)
    tags_json = Column(Text, default="[]", nullable=False)
    is_policy = Column(Boolean, default=False, nullable=False)
    source_url = Column(String(255), default="", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class ApprovalHistory(Base):
    __tablename__ = "approval_history"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    reviewer_name = Column(String(120), default="Support Agent", nullable=False)
    action = Column(String(40), nullable=False)
    previous_value = Column(Text, default="", nullable=False)
    new_value = Column(Text, default="", nullable=False)
    notes = Column(Text, default="", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    ticket = relationship("Ticket", back_populates="approvals")


class EvaluationResult(Base):
    __tablename__ = "evaluation_results"

    id = Column(Integer, primary_key=True, index=True)
    run_id = Column(String(64), unique=True, index=True, nullable=False)
    total_cases = Column(Integer, nullable=False)
    ticket_classification_accuracy = Column(Float, nullable=False)
    priority_classification_accuracy = Column(Float, nullable=False)
    sentiment_detection_accuracy = Column(Float, nullable=False)
    response_quality_score = Column(Float, nullable=False)
    knowledge_grounding_rate = Column(Float, nullable=False)
    escalation_precision = Column(Float, nullable=False)
    escalation_recall = Column(Float, nullable=False)
    escalation_f1 = Column(Float, nullable=False)
    avg_processing_time_ms = Column(Float, nullable=False)
    ai_mode = Column(String(20), nullable=False)
    model_used = Column(String(80), nullable=False)
    per_case_results_json = Column(Text, default="[]", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class AgentExecutionLog(Base):
    __tablename__ = "agent_execution_logs"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(Integer, ForeignKey("tickets.id", ondelete="CASCADE"), nullable=False, index=True)
    agent_name = Column(String(80), nullable=False)
    step_order = Column(Integer, nullable=False)
    status = Column(String(30), default="completed", nullable=False)
    input_summary_json = Column(Text, default="{}", nullable=False)
    output_summary_json = Column(Text, default="{}", nullable=False)
    tool_calls_json = Column(Text, default="[]", nullable=False)
    duration_ms = Column(Float, default=0.0, nullable=False)
    error_message = Column(Text, default="", nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    ticket = relationship("Ticket", back_populates="execution_logs")
