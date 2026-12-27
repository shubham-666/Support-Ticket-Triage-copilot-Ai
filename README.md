# Support Ticket Triage Copilot [Live demo (https://support-ticket-triage-copilot.vercel.app/)]

**Giftabled Foundation – Agentic AI Engineering Final Assessment**

An end-to-end, production-structured **Support Ticket Triage Copilot** powered by a controlled 5-agent workflow, structured Pydantic state transitions, tool calling, SQLite persistence, a 30-ticket evaluation framework, and a responsive Next.js SaaS dashboard with mandatory **Human-in-the-Loop (HITL)** approval.

## Key Capabilities
- **5-Agent Controlled Workflow:** Understanding (with Prompt Injection detection) → Classification & Sentiment → Knowledge & Policy Retrieval → Grounded Response Generation → Quality Validation & Escalation.
- **7 Usable Tools:** `classify_ticket()`, `detect_sentiment()`, `search_knowledge_base()`, `get_support_policy()`, `generate_reply()`, `validate_response()`, `recommend_escalation()`.
- **Dual AI Engine:** Uses the official **OpenAI API** (with structured JSON outputs, tool calling, timeouts, and retries) when `OPENAI_API_KEY` is set, and automatically provides a clearly labeled **Mock Mode** for offline/local testing.
- **Human-in-the-Loop:** Support agents can review AI classifications, override priority/category, edit replies, approve/reject drafts, escalate tickets, and log internal notes. Replies are never auto-sent.
- **7-Page Next.js Dashboard:** Dashboard, All Tickets, Ticket Details, AI Analysis, Knowledge Base, Evaluation, and Settings.

## Documentation
- [System Architecture](docs/architecture.md)
- [Multi-Agent Workflow & Tools](docs/workflow.md)
- [Evaluation Methodology & Results](docs/evaluation.md)
- [Setup & Execution Guide](docs/setup.md)

## Quick Start
1. **Backend:** `cd backend && python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && uvicorn main:app --port 8000`
2. **Frontend:** `cd frontend && npm install && npm run dev`
3. **Tests:** `cd backend && pytest -v`
4. **Evaluation:** `cd backend && python -m app.evaluation.run_eval`
