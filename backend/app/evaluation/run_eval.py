import json
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[2]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import get_settings  # noqa: E402
from app.database.session import SessionLocal, init_db  # noqa: E402
from app.evaluation.evaluator import REPORT_PATH, run_evaluation_suite  # noqa: E402
from app.services.knowledge_service import seed_knowledge_base  # noqa: E402


def main():
    settings = get_settings()
    init_db()
    db = SessionLocal()
    try:
        seed_knowledge_base(db)
        result = run_evaluation_suite(db=db, settings=settings, limit=30)
        summary = {
            "run_id": result.run_id,
            "total_cases": result.total_cases,
            "ai_mode": result.ai_mode,
            "model_used": result.model_used,
            "ticket_classification_accuracy": result.ticket_classification_accuracy,
            "priority_classification_accuracy": result.priority_classification_accuracy,
            "sentiment_detection_accuracy": result.sentiment_detection_accuracy,
            "response_quality_score": result.response_quality_score,
            "knowledge_grounding_rate": result.knowledge_grounding_rate,
            "escalation_precision": result.escalation_precision,
            "escalation_recall": result.escalation_recall,
            "escalation_f1": result.escalation_f1,
            "avg_processing_time_ms": result.avg_processing_time_ms,
            "report_path": str(REPORT_PATH),
        }
        print(json.dumps(summary, indent=2))
    finally:
        db.close()


if __name__ == "__main__":
    main()
