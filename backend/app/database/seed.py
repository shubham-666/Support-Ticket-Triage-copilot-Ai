from sqlalchemy.orm import Session

from app.config import Settings
from app.evaluation.evaluator import load_synthetic_dataset
from app.models.db_models import Ticket
from app.schemas.ticket import TicketCreate
from app.services.knowledge_service import seed_knowledge_base
from app.services.ticket_service import create_ticket


def seed_initial_data(db: Session, settings: Settings) -> None:
    """Seed KB documents and initial sample tickets if database is fresh."""
    seed_knowledge_base(db)

    if db.query(Ticket).count() == 0:
        # Seed 6 diverse tickets from synthetic dataset so dashboard has immediate live data
        sample_indices = [0, 1, 6, 11, 16, 20]
        dataset = load_synthetic_dataset(limit=30)
        for idx in sample_indices:
            case = dataset[idx]
            create_ticket(
                db,
                TicketCreate(
                    customer_name=case["customer_name"],
                    customer_email=case["customer_email"],
                    subject=case["subject"],
                    message=case["message"],
                    auto_triage=True,
                ),
                settings=settings,
            )
