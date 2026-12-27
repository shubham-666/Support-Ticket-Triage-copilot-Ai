import json
import uuid
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session

from app.agents.orchestrator import TicketTriageOrchestrator
from app.config import Settings
from app.models.db_models import (
    AgentExecutionLog,
    ApprovalHistory,
    GeneratedResponse,
    Ticket,
    TicketAnalysis,
    utcnow,
)
from app.schemas.agent import WorkflowState
from app.schemas.ticket import (
    AgentExecutionLogOut,
    ApprovalActionRequest,
    ApprovalHistoryOut,
    GeneratedResponseOut,
    TicketAnalysisOut,
    TicketCreate,
    TicketDetailOut,
    TicketSummaryOut,
    TicketUpdate,
)


def _generate_ticket_code(db: Session) -> str:
    count = db.query(Ticket).count() + 1
    suffix = uuid.uuid4().hex[:4].upper()
    return f"TKT-{count:04d}-{suffix}"


def create_ticket(db: Session, payload: TicketCreate, settings: Settings) -> Ticket:
    ticket = Ticket(
        ticket_code=_generate_ticket_code(db),
        customer_name=payload.customer_name.strip(),
        customer_email=str(payload.customer_email).strip(),
        subject=payload.subject.strip(),
        message=payload.message.strip(),
        status="open",
        priority="Medium",
        category="General Inquiry",
        escalated=False,
    )
    db.add(ticket)
    db.commit()
    db.refresh(ticket)

    if payload.auto_triage:
        run_triage_for_ticket(db, ticket, settings)
        db.refresh(ticket)

    return ticket


def run_triage_for_ticket(db: Session, ticket: Ticket, settings: Settings) -> WorkflowState:
    state = WorkflowState(
        ticket_id=ticket.id,
        ticket_code=ticket.ticket_code,
        customer_name=ticket.customer_name,
        customer_email=ticket.customer_email,
        subject=ticket.subject,
        message=ticket.message,
    )
    orchestrator = TicketTriageOrchestrator(db=db, settings=settings)
    result_state = orchestrator.run(state)

    understanding = result_state.understanding
    classification = result_state.classification
    knowledge = result_state.knowledge
    response = result_state.response
    quality = result_state.quality

    # Persist TicketAnalysis
    analysis = TicketAnalysis(
        ticket_id=ticket.id,
        actual_issue=understanding.actual_issue if understanding else ticket.subject,
        entities_json=json.dumps(understanding.entities if understanding else {}),
        missing_info_json=json.dumps(understanding.missing_information if understanding else []),
        predicted_category=classification.category if classification else "Other",
        predicted_priority=classification.priority if classification else "Medium",
        sentiment=classification.sentiment if classification else "Neutral",
        sentiment_score=classification.sentiment_score if classification else 0.0,
        confidence_score=classification.confidence_score if classification else 0.5,
        low_confidence_flag=quality.low_confidence_flag if quality else False,
        prompt_injection_detected=understanding.prompt_injection_detected if understanding else False,
        injection_details=understanding.injection_details if understanding else "",
        escalation_recommended=quality.escalation_recommended if quality else False,
        escalation_reason=quality.escalation_reason if quality else "",
        ai_mode=result_state.ai_mode,
        model_used=result_state.model_used,
        processing_time_ms=result_state.total_duration_ms,
        status="completed",
    )
    db.add(analysis)

    # Persist GeneratedResponse
    sources_dicts = [s.model_dump() for s in (knowledge.sources if knowledge else [])]
    gen_resp = GeneratedResponse(
        ticket_id=ticket.id,
        draft_reply=response.draft_reply if response else "",
        edited_reply=None,
        final_reply=None,
        grounding_score=quality.grounding_score if quality else 0.0,
        grounded_sources_json=json.dumps(sources_dicts),
        unsupported_claims_json=json.dumps(quality.unsupported_claims if quality else []),
        validation_passed=quality.validation_passed if quality else False,
        validation_notes=quality.validation_notes if quality else "",
        approval_status="pending",
    )
    db.add(gen_resp)

    # Persist AgentExecutionLogs
    for step in result_state.step_records:
        log = AgentExecutionLog(
            ticket_id=ticket.id,
            agent_name=step.agent_name,
            step_order=step.step_order,
            status=step.status,
            input_summary_json=json.dumps(step.input_summary),
            output_summary_json=json.dumps(step.output_summary),
            tool_calls_json=json.dumps([tc.model_dump() for tc in step.tool_calls]),
            duration_ms=step.duration_ms,
            error_message=step.error_message,
        )
        db.add(log)

    # Update ticket summary fields (never auto-send!)
    ticket.category = classification.category if classification else ticket.category
    ticket.priority = classification.priority if classification else ticket.priority
    ticket.status = "in_review"
    ticket.updated_at = utcnow()
    if quality and quality.escalation_recommended:
        ticket.escalated = True

    db.commit()
    return result_state


def apply_human_action(db: Session, ticket: Ticket, req: ApprovalActionRequest) -> Ticket:
    latest_resp = (
        db.query(GeneratedResponse)
        .filter(GeneratedResponse.ticket_id == ticket.id)
        .order_by(GeneratedResponse.id.desc())
        .first()
    )

    prev_val = ""
    new_val = ""

    if req.action == "approve":
        if latest_resp:
            prev_val = latest_resp.approval_status
            final_text = req.edited_reply.strip() if req.edited_reply and req.edited_reply.strip() else (
                latest_resp.edited_reply or latest_resp.draft_reply
            )
            if req.edited_reply and req.edited_reply.strip():
                latest_resp.edited_reply = req.edited_reply.strip()
            latest_resp.final_reply = final_text
            latest_resp.approval_status = "approved"
            latest_resp.updated_at = utcnow()
        ticket.status = "approved"
        new_val = "approved"

    elif req.action == "reject":
        if latest_resp:
            prev_val = latest_resp.approval_status
            latest_resp.approval_status = "rejected"
            latest_resp.updated_at = utcnow()
        ticket.status = "open"
        new_val = "rejected"

    elif req.action == "edit":
        if latest_resp and req.edited_reply is not None:
            prev_val = latest_resp.edited_reply or latest_resp.draft_reply
            latest_resp.edited_reply = req.edited_reply.strip()
            latest_resp.approval_status = "edited"
            latest_resp.updated_at = utcnow()
            new_val = "edited"

    elif req.action == "escalate":
        prev_val = str(ticket.escalated)
        ticket.escalated = True
        ticket.status = "escalated"
        new_val = "True (escalated)"

    elif req.action == "override_priority":
        if req.priority:
            prev_val = ticket.priority
            ticket.priority = req.priority
            new_val = req.priority

    elif req.action == "override_category":
        if req.category:
            prev_val = ticket.category
            ticket.category = req.category
            new_val = req.category

    elif req.action == "add_note":
        prev_val = ticket.internal_notes
        if req.notes.strip():
            sep = "\n" if ticket.internal_notes else ""
            ticket.internal_notes = f"{ticket.internal_notes}{sep}[{req.reviewer_name}] {req.notes.strip()}"
        new_val = req.notes.strip()

    if req.notes.strip() and req.action != "add_note":
        sep = "\n" if ticket.internal_notes else ""
        ticket.internal_notes = f"{ticket.internal_notes}{sep}[{req.reviewer_name} - {req.action}] {req.notes.strip()}"

    ticket.updated_at = utcnow()

    history = ApprovalHistory(
        ticket_id=ticket.id,
        reviewer_name=req.reviewer_name,
        action=req.action,
        previous_value=prev_val[:500],
        new_value=new_val[:500],
        notes=req.notes.strip(),
    )
    db.add(history)
    db.commit()
    db.refresh(ticket)
    return ticket


def update_ticket_fields(db: Session, ticket: Ticket, payload: TicketUpdate) -> Ticket:
    if payload.status is not None:
        ticket.status = payload.status
    if payload.priority is not None:
        ticket.priority = payload.priority
    if payload.category is not None:
        ticket.category = payload.category
    if payload.escalated is not None:
        ticket.escalated = payload.escalated
    if payload.internal_notes is not None:
        ticket.internal_notes = payload.internal_notes
    ticket.updated_at = utcnow()
    db.commit()
    db.refresh(ticket)
    return ticket


def serialize_ticket_summary(db: Session, t: Ticket) -> TicketSummaryOut:
    latest_analysis = (
        db.query(TicketAnalysis)
        .filter(TicketAnalysis.ticket_id == t.id)
        .order_by(TicketAnalysis.id.desc())
        .first()
    )
    latest_resp = (
        db.query(GeneratedResponse)
        .filter(GeneratedResponse.ticket_id == t.id)
        .order_by(GeneratedResponse.id.desc())
        .first()
    )
    return TicketSummaryOut(
        id=t.id,
        ticket_code=t.ticket_code,
        customer_name=t.customer_name,
        customer_email=t.customer_email,
        subject=t.subject,
        message=t.message,
        status=t.status,
        priority=t.priority,
        category=t.category,
        escalated=t.escalated,
        internal_notes=t.internal_notes,
        created_at=t.created_at,
        updated_at=t.updated_at,
        latest_confidence=latest_analysis.confidence_score if latest_analysis else None,
        latest_sentiment=latest_analysis.sentiment if latest_analysis else None,
        approval_status=latest_resp.approval_status if latest_resp else None,
    )


def serialize_ticket_detail(db: Session, t: Ticket) -> TicketDetailOut:
    summary = serialize_ticket_summary(db, t)
    latest_analysis = (
        db.query(TicketAnalysis)
        .filter(TicketAnalysis.ticket_id == t.id)
        .order_by(TicketAnalysis.id.desc())
        .first()
    )
    latest_resp = (
        db.query(GeneratedResponse)
        .filter(GeneratedResponse.ticket_id == t.id)
        .order_by(GeneratedResponse.id.desc())
        .first()
    )
    approvals = (
        db.query(ApprovalHistory)
        .filter(ApprovalHistory.ticket_id == t.id)
        .order_by(ApprovalHistory.id.desc())
        .all()
    )
    logs = (
        db.query(AgentExecutionLog)
        .filter(AgentExecutionLog.ticket_id == t.id)
        .order_by(AgentExecutionLog.id.asc())
        .all()
    )

    analysis_out = None
    if latest_analysis:
        analysis_out = TicketAnalysisOut(
            id=latest_analysis.id,
            ticket_id=latest_analysis.ticket_id,
            actual_issue=latest_analysis.actual_issue,
            entities=json.loads(latest_analysis.entities_json or "{}"),
            missing_info=json.loads(latest_analysis.missing_info_json or "[]"),
            predicted_category=latest_analysis.predicted_category,
            predicted_priority=latest_analysis.predicted_priority,
            sentiment=latest_analysis.sentiment,
            sentiment_score=latest_analysis.sentiment_score,
            confidence_score=latest_analysis.confidence_score,
            low_confidence_flag=latest_analysis.low_confidence_flag,
            prompt_injection_detected=latest_analysis.prompt_injection_detected,
            injection_details=latest_analysis.injection_details,
            escalation_recommended=latest_analysis.escalation_recommended,
            escalation_reason=latest_analysis.escalation_reason,
            ai_mode=latest_analysis.ai_mode,
            model_used=latest_analysis.model_used,
            processing_time_ms=latest_analysis.processing_time_ms,
            status=latest_analysis.status,
            created_at=latest_analysis.created_at,
        )

    resp_out = None
    if latest_resp:
        resp_out = GeneratedResponseOut(
            id=latest_resp.id,
            ticket_id=latest_resp.ticket_id,
            draft_reply=latest_resp.draft_reply,
            edited_reply=latest_resp.edited_reply,
            final_reply=latest_resp.final_reply,
            grounding_score=latest_resp.grounding_score,
            grounded_sources=json.loads(latest_resp.grounded_sources_json or "[]"),
            unsupported_claims=json.loads(latest_resp.unsupported_claims_json or "[]"),
            validation_passed=latest_resp.validation_passed,
            validation_notes=latest_resp.validation_notes,
            approval_status=latest_resp.approval_status,
            created_at=latest_resp.created_at,
            updated_at=latest_resp.updated_at,
        )

    return TicketDetailOut(
        **summary.model_dump(),
        analysis=analysis_out,
        response=resp_out,
        approvals=[
            ApprovalHistoryOut(
                id=a.id,
                ticket_id=a.ticket_id,
                reviewer_name=a.reviewer_name,
                action=a.action,
                previous_value=a.previous_value,
                new_value=a.new_value,
                notes=a.notes,
                created_at=a.created_at,
            )
            for a in approvals
        ],
        execution_logs=[
            AgentExecutionLogOut(
                id=l.id,
                ticket_id=l.ticket_id,
                agent_name=l.agent_name,
                step_order=l.step_order,
                status=l.status,
                input_summary=json.loads(l.input_summary_json or "{}"),
                output_summary=json.loads(l.output_summary_json or "{}"),
                tool_calls=json.loads(l.tool_calls_json or "[]"),
                duration_ms=l.duration_ms,
                error_message=l.error_message,
                created_at=l.created_at,
            )
            for l in logs
        ],
    )
