import json
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.config import Settings, get_settings
from app.database.session import get_db
from app.evaluation.evaluator import run_evaluation_suite
from app.models.db_models import (
    AgentExecutionLog,
    EvaluationResult,
    GeneratedResponse,
    KnowledgeDocument,
    Ticket,
    TicketAnalysis,
)
from app.schemas.evaluation import (
    DashboardStatsOut,
    EvaluationResultOut,
    EvaluationRunRequest,
    RuntimeSettingsOut,
    RuntimeSettingsUpdate,
)
from app.schemas.knowledge import (
    KnowledgeDocCreate,
    KnowledgeDocOut,
    KnowledgeSearchRequest,
)
from app.schemas.ticket import (
    ApprovalActionRequest,
    TicketCreate,
    TicketDetailOut,
    TicketSummaryOut,
    TicketUpdate,
)
from app.services.knowledge_service import search_knowledge_base_docs
from app.services.ticket_service import (
    apply_human_action,
    create_ticket,
    run_triage_for_ticket,
    serialize_ticket_detail,
    serialize_ticket_summary,
    update_ticket_fields,
)

router = APIRouter(prefix="/api", tags=["api"])


@router.get("/dashboard/stats", response_model=DashboardStatsOut)
def get_dashboard_stats(
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    tickets = db.query(Ticket).order_by(Ticket.created_at.desc()).all()
    analyses = db.query(TicketAnalysis).all()
    responses = db.query(GeneratedResponse).all()

    total = len(tickets)
    open_tickets = sum(1 for t in tickets if t.status in ("open", "in_review"))
    high_priority = sum(1 for t in tickets if t.priority in ("High", "Critical"))
    resolved = sum(1 for t in tickets if t.status in ("approved", "resolved"))
    escalated = sum(1 for t in tickets if t.escalated or t.status == "escalated")
    pending_approval = sum(1 for r in responses if r.approval_status == "pending")

    cat_dist: dict[str, int] = {}
    prio_dist: dict[str, int] = {}
    sent_dist: dict[str, int] = {}

    for t in tickets:
        cat_dist[t.category] = cat_dist.get(t.category, 0) + 1
        prio_dist[t.priority] = prio_dist.get(t.priority, 0) + 1

    for a in analyses:
        sent_dist[a.sentiment] = sent_dist.get(a.sentiment, 0) + 1

    avg_conf = round(sum(a.confidence_score for a in analyses) / len(analyses), 3) if analyses else 0.0
    avg_ground = round(sum(r.grounding_score for r in responses) / len(responses), 3) if responses else 0.0
    avg_time = round(sum(a.processing_time_ms for a in analyses) / len(analyses), 2) if analyses else 0.0

    recent = [serialize_ticket_summary(db, t).model_dump() for t in tickets[:6]]

    return DashboardStatsOut(
        total_tickets=total,
        open_tickets=open_tickets,
        high_priority_tickets=high_priority,
        resolved_tickets=resolved,
        escalated_tickets=escalated,
        pending_approval_tickets=pending_approval,
        category_distribution=cat_dist,
        priority_distribution=prio_dist,
        sentiment_distribution=sent_dist,
        avg_confidence=avg_conf,
        avg_grounding_score=avg_ground,
        avg_processing_time_ms=avg_time,
        ai_mode=settings.effective_ai_mode,
        model_used=settings.openai_model if settings.effective_ai_mode == "openai" else "mock-deterministic-v1",
        recent_tickets=recent,
    )


@router.get("/tickets", response_model=List[TicketSummaryOut])
def list_tickets(
    status: Optional[str] = Query(default=None),
    category: Optional[str] = Query(default=None),
    priority: Optional[str] = Query(default=None),
    search: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(Ticket)
    if status and status != "all":
        q = q.filter(Ticket.status == status)
    if category and category != "all":
        q = q.filter(Ticket.category == category)
    if priority and priority != "all":
        q = q.filter(Ticket.priority == priority)
    tickets = q.order_by(Ticket.created_at.desc()).all()
    if search:
        s = search.lower()
        tickets = [
            t for t in tickets
            if s in t.subject.lower() or s in t.message.lower() or s in t.customer_name.lower() or s in t.ticket_code.lower()
        ]
    return [serialize_ticket_summary(db, t) for t in tickets]


@router.post("/tickets", response_model=TicketDetailOut, status_code=201)
def create_new_ticket(
    payload: TicketCreate,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    ticket = create_ticket(db, payload, settings)
    return serialize_ticket_detail(db, ticket)


@router.get("/tickets/{ticket_id}", response_model=TicketDetailOut)
def get_ticket_detail(ticket_id: int, db: Session = Depends(get_db)):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return serialize_ticket_detail(db, ticket)


@router.patch("/tickets/{ticket_id}", response_model=TicketDetailOut)
def patch_ticket(
    ticket_id: int,
    payload: TicketUpdate,
    db: Session = Depends(get_db),
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    ticket = update_ticket_fields(db, ticket, payload)
    return serialize_ticket_detail(db, ticket)


@router.post("/tickets/{ticket_id}/triage", response_model=TicketDetailOut)
def trigger_triage(
    ticket_id: int,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    run_triage_for_ticket(db, ticket, settings)
    db.refresh(ticket)
    return serialize_ticket_detail(db, ticket)


@router.post("/tickets/{ticket_id}/action", response_model=TicketDetailOut)
def human_approval_action(
    ticket_id: int,
    payload: ApprovalActionRequest,
    db: Session = Depends(get_db),
):
    ticket = db.query(Ticket).filter(Ticket.id == ticket_id).first()
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    ticket = apply_human_action(db, ticket, payload)
    return serialize_ticket_detail(db, ticket)


@router.get("/analysis")
def list_ai_analyses(db: Session = Depends(get_db)):
    analyses = db.query(TicketAnalysis).order_by(TicketAnalysis.id.desc()).limit(50).all()
    items = []
    for a in analyses:
        t = db.query(Ticket).filter(Ticket.id == a.ticket_id).first()
        logs = (
            db.query(AgentExecutionLog)
            .filter(AgentExecutionLog.ticket_id == a.ticket_id)
            .order_by(AgentExecutionLog.step_order.asc())
            .all()
        )
        items.append(
            {
                "analysis_id": a.id,
                "ticket_id": a.ticket_id,
                "ticket_code": t.ticket_code if t else "",
                "subject": t.subject if t else "",
                "actual_issue": a.actual_issue,
                "predicted_category": a.predicted_category,
                "predicted_priority": a.predicted_priority,
                "sentiment": a.sentiment,
                "confidence_score": a.confidence_score,
                "low_confidence_flag": a.low_confidence_flag,
                "prompt_injection_detected": a.prompt_injection_detected,
                "escalation_recommended": a.escalation_recommended,
                "escalation_reason": a.escalation_reason,
                "ai_mode": a.ai_mode,
                "model_used": a.model_used,
                "processing_time_ms": a.processing_time_ms,
                "created_at": a.created_at,
                "steps": [
                    {
                        "agent_name": l.agent_name,
                        "step_order": l.step_order,
                        "status": l.status,
                        "duration_ms": l.duration_ms,
                        "tool_calls": json.loads(l.tool_calls_json or "[]"),
                    }
                    for l in logs[-5:]
                ],
            }
        )
    return items


@router.get("/knowledge", response_model=List[KnowledgeDocOut])
def list_knowledge_docs(db: Session = Depends(get_db)):
    docs = db.query(KnowledgeDocument).order_by(KnowledgeDocument.doc_code.asc()).all()
    return [
        KnowledgeDocOut(
            id=d.id,
            doc_code=d.doc_code,
            title=d.title,
            category=d.category,
            content=d.content,
            tags=json.loads(d.tags_json or "[]"),
            is_policy=d.is_policy,
            source_url=d.source_url,
            created_at=d.created_at,
            updated_at=d.updated_at,
        )
        for d in docs
    ]


@router.post("/knowledge", response_model=KnowledgeDocOut, status_code=201)
def create_knowledge_doc(payload: KnowledgeDocCreate, db: Session = Depends(get_db)):
    existing = db.query(KnowledgeDocument).filter(KnowledgeDocument.doc_code == payload.doc_code).first()
    if existing:
        raise HTTPException(status_code=400, detail="Document code already exists")
    doc = KnowledgeDocument(
        doc_code=payload.doc_code.strip(),
        title=payload.title.strip(),
        category=payload.category.strip(),
        content=payload.content.strip(),
        tags_json=json.dumps(payload.tags),
        is_policy=payload.is_policy,
        source_url=payload.source_url.strip(),
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return KnowledgeDocOut(
        id=doc.id,
        doc_code=doc.doc_code,
        title=doc.title,
        category=doc.category,
        content=doc.content,
        tags=json.loads(doc.tags_json or "[]"),
        is_policy=doc.is_policy,
        source_url=doc.source_url,
        created_at=doc.created_at,
        updated_at=doc.updated_at,
    )


@router.post("/knowledge/search")
def search_knowledge_endpoint(payload: KnowledgeSearchRequest, db: Session = Depends(get_db)):
    results = search_knowledge_base_docs(
        db,
        query=payload.query,
        category=payload.category,
        top_k=payload.top_k,
    )
    return [r.model_dump() for r in results]


def _serialize_eval(ev: EvaluationResult) -> EvaluationResultOut:
    return EvaluationResultOut(
        id=ev.id,
        run_id=ev.run_id,
        total_cases=ev.total_cases,
        ticket_classification_accuracy=ev.ticket_classification_accuracy,
        priority_classification_accuracy=ev.priority_classification_accuracy,
        sentiment_detection_accuracy=ev.sentiment_detection_accuracy,
        response_quality_score=ev.response_quality_score,
        knowledge_grounding_rate=ev.knowledge_grounding_rate,
        escalation_precision=ev.escalation_precision,
        escalation_recall=ev.escalation_recall,
        escalation_f1=ev.escalation_f1,
        avg_processing_time_ms=ev.avg_processing_time_ms,
        ai_mode=ev.ai_mode,
        model_used=ev.model_used,
        per_case_results=json.loads(ev.per_case_results_json or "[]"),
        created_at=ev.created_at,
    )


@router.get("/evaluation/latest", response_model=Optional[EvaluationResultOut])
def get_latest_evaluation(db: Session = Depends(get_db)):
    ev = db.query(EvaluationResult).order_by(EvaluationResult.id.desc()).first()
    if not ev:
        return None
    return _serialize_eval(ev)


@router.get("/evaluation/history", response_model=List[EvaluationResultOut])
def get_evaluation_history(db: Session = Depends(get_db)):
    rows = db.query(EvaluationResult).order_by(EvaluationResult.id.desc()).limit(20).all()
    return [_serialize_eval(r) for r in rows]


@router.post("/evaluation/run", response_model=EvaluationResultOut)
def trigger_evaluation(
    payload: EvaluationRunRequest,
    db: Session = Depends(get_db),
    settings: Settings = Depends(get_settings),
):
    ev = run_evaluation_suite(db=db, settings=settings, limit=payload.limit)
    return _serialize_eval(ev)


@router.get("/settings", response_model=RuntimeSettingsOut)
def read_runtime_settings(settings: Settings = Depends(get_settings)):
    return RuntimeSettingsOut(
        ai_mode=settings.ai_mode,
        effective_ai_mode=settings.effective_ai_mode,
        openai_model=settings.openai_model,
        openai_key_configured=bool(settings.openai_api_key.strip()),
        confidence_threshold=settings.confidence_threshold,
        ai_timeout_seconds=settings.ai_timeout_seconds,
        ai_max_retries=settings.ai_max_retries,
    )


@router.patch("/settings", response_model=RuntimeSettingsOut)
def update_runtime_settings(
    payload: RuntimeSettingsUpdate,
    settings: Settings = Depends(get_settings),
):
    if payload.ai_mode is not None and payload.ai_mode in ("auto", "openai", "mock"):
        settings.ai_mode = payload.ai_mode
    if payload.openai_model is not None and payload.openai_model.strip():
        settings.openai_model = payload.openai_model.strip()
    if payload.confidence_threshold is not None and 0.1 <= payload.confidence_threshold <= 0.99:
        settings.confidence_threshold = payload.confidence_threshold

    return RuntimeSettingsOut(
        ai_mode=settings.ai_mode,
        effective_ai_mode=settings.effective_ai_mode,
        openai_model=settings.openai_model,
        openai_key_configured=bool(settings.openai_api_key.strip()),
        confidence_threshold=settings.confidence_threshold,
        ai_timeout_seconds=settings.ai_timeout_seconds,
        ai_max_retries=settings.ai_max_retries,
    )
