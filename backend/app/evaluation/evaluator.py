import json
import uuid
import os
from pathlib import Path
from typing import Any, Dict, List
from sqlalchemy.orm import Session

from app.agents.orchestrator import TicketTriageOrchestrator
from app.config import Settings
from app.models.db_models import EvaluationResult
from app.schemas.agent import WorkflowState

DATASET_PATH = Path(__file__).resolve().parents[2] / "datasets" / "synthetic_tickets.json"
REPORT_PATH = (
    Path("/tmp/latest_evaluation_report.json")
    if os.environ.get("VERCEL")
    else Path(__file__).resolve().parents[2] / "datasets" / "latest_evaluation_report.json"
)


def load_synthetic_dataset(limit: int = 30) -> List[Dict[str, Any]]:
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data[:limit]


def run_evaluation_suite(
    db: Session,
    settings: Settings,
    limit: int = 30,
) -> EvaluationResult:
    cases = load_synthetic_dataset(limit=max(20, min(limit, 30)))
    orchestrator = TicketTriageOrchestrator(db=db, settings=settings)

    cat_correct = 0
    prio_correct = 0
    sent_correct = 0
    grounded_count = 0
    quality_scores: List[float] = []
    durations: List[float] = []

    tp = fp = fn = 0
    per_case_results: List[Dict[str, Any]] = []

    for idx, case in enumerate(cases, start=1):
        state = WorkflowState(
            ticket_id=0,
            ticket_code=case["case_id"],
            customer_name=case["customer_name"],
            customer_email=case["customer_email"],
            subject=case["subject"],
            message=case["message"],
        )
        res = orchestrator.run(state)

        pred_cat = res.classification.category if res.classification else "Other"
        pred_prio = res.classification.priority if res.classification else "Medium"
        pred_sent = res.classification.sentiment if res.classification else "Neutral"
        pred_esc = res.quality.escalation_recommended if res.quality else False
        grounding = res.quality.grounding_score if res.quality else 0.0
        val_passed = res.quality.validation_passed if res.quality else False
        conf = res.classification.confidence_score if res.classification else 0.0

        c_match = pred_cat == case["expected_category"]
        p_match = pred_prio == case["expected_priority"]
        s_match = pred_sent == case["expected_sentiment"]
        e_expected = bool(case["expected_escalation"])

        if c_match:
            cat_correct += 1
        if p_match:
            prio_correct += 1
        if s_match:
            sent_correct += 1
        if grounding >= 0.60 and val_passed:
            grounded_count += 1

        # Escalation confusion matrix
        if pred_esc and e_expected:
            tp += 1
        elif pred_esc and not e_expected:
            fp += 1
        elif not pred_esc and e_expected:
            fn += 1

        # Response quality score combines validation_passed, grounding, and non-empty reply
        reply_len = len(res.response.draft_reply) if res.response else 0
        rq = round(
            (0.45 if val_passed else 0.15)
            + 0.40 * grounding
            + (0.15 if reply_len >= 100 else 0.05),
            3,
        )
        quality_scores.append(min(1.0, rq))
        durations.append(res.total_duration_ms)

        per_case_results.append(
            {
                "case_id": case["case_id"],
                "subject": case["subject"],
                "expected_category": case["expected_category"],
                "predicted_category": pred_cat,
                "category_match": c_match,
                "expected_priority": case["expected_priority"],
                "predicted_priority": pred_prio,
                "priority_match": p_match,
                "expected_sentiment": case["expected_sentiment"],
                "predicted_sentiment": pred_sent,
                "sentiment_match": s_match,
                "expected_escalation": e_expected,
                "predicted_escalation": pred_esc,
                "grounding_score": grounding,
                "confidence_score": conf,
                "validation_passed": val_passed,
                "processing_time_ms": res.total_duration_ms,
            }
        )

    total = len(cases)
    cat_acc = round(cat_correct / total, 4)
    prio_acc = round(prio_correct / total, 4)
    sent_acc = round(sent_correct / total, 4)
    ground_rate = round(grounded_count / total, 4)
    resp_quality = round(sum(quality_scores) / total, 4)
    avg_time = round(sum(durations) / total, 2)

    precision = round(tp / (tp + fp), 4) if (tp + fp) > 0 else 1.0
    recall = round(tp / (tp + fn), 4) if (tp + fn) > 0 else 1.0
    f1 = (
        round((2 * precision * recall) / (precision + recall), 4)
        if (precision + recall) > 0
        else 0.0
    )

    run_id = f"eval-{uuid.uuid4().hex[:10]}"
    eval_row = EvaluationResult(
        run_id=run_id,
        total_cases=total,
        ticket_classification_accuracy=cat_acc,
        priority_classification_accuracy=prio_acc,
        sentiment_detection_accuracy=sent_acc,
        response_quality_score=resp_quality,
        knowledge_grounding_rate=ground_rate,
        escalation_precision=precision,
        escalation_recall=recall,
        escalation_f1=f1,
        avg_processing_time_ms=avg_time,
        ai_mode=orchestrator.ai_mode,
        model_used=orchestrator.model_used,
        per_case_results_json=json.dumps(per_case_results),
    )
    db.add(eval_row)
    db.commit()
    db.refresh(eval_row)

    # Save JSON report artifact on disk
    report_payload = {
        "run_id": eval_row.run_id,
        "total_cases": eval_row.total_cases,
        "ticket_classification_accuracy": eval_row.ticket_classification_accuracy,
        "priority_classification_accuracy": eval_row.priority_classification_accuracy,
        "sentiment_detection_accuracy": eval_row.sentiment_detection_accuracy,
        "response_quality_score": eval_row.response_quality_score,
        "knowledge_grounding_rate": eval_row.knowledge_grounding_rate,
        "escalation_precision": eval_row.escalation_precision,
        "escalation_recall": eval_row.escalation_recall,
        "escalation_f1": eval_row.escalation_f1,
        "avg_processing_time_ms": eval_row.avg_processing_time_ms,
        "ai_mode": eval_row.ai_mode,
        "model_used": eval_row.model_used,
        "per_case_results": per_case_results,
    }
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(report_payload, f, indent=2)

    return eval_row
