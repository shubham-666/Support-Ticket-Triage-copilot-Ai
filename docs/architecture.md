# System Architecture — Support Ticket Triage Copilot

## 1. Problem Statement
Customer support teams receive high volumes of unstructured tickets spanning billing discrepancies, account lockouts, technical errors, refund requests, and urgent security/compliance escalations. Manual triage is slow, inconsistent, and error-prone, while naive LLM auto-responders risk hallucinating policies, missing critical context, or executing unauthorized actions.

## 2. Proposed Solution
**Support Ticket Triage Copilot** is a controlled, 5-agent Agentic AI system with explicit state transitions, structured Pydantic contracts, real tool calls, SQLite persistence, and mandatory **Human-in-the-Loop (HITL)** approval before any customer reply is finalized.

## 3. High-Level System Architecture

```mermaid
flowchart LR
    User["Customer / Support Agent"] -->|"Next.js Dashboard (Port 3000)"| FE["Next.js + TypeScript + Tailwind UI"]
    FE -->|"REST API (JSON)"| API["FastAPI Backend (Port 8000)"]
    API --> Orch["5-Agent Workflow Orchestrator"]
    Orch -->|"Structured WorkflowState"| Tools["7 Agent Tools (KB, Policy, Classify, Sentiment, Validate, Escalate)"]
    Orch -->|"OpenAI SDK / Mock Mode"| LLM["OpenAI API or Deterministic Local Engine"]
    API --> DB[("SQLite + SQLAlchemy ORM")]
    Tools --> DB
    Eval["Evaluation Module (30 Synthetic Tickets)"] --> Orch
    Eval --> DB
```

## 4. Multi-Agent Responsibilities & Communication
Agents never pass uncontrolled free-text; they read and mutate a shared [`WorkflowState`](file:///home/antigravity/support-ticket-triage/backend/app/schemas/agent.py) Pydantic model:
1. **Agent 1: Ticket Understanding Agent** — Sanitizes untrusted input, detects prompt injection, extracts entities (invoice IDs, error codes, emails), and identifies missing information.
2. **Agent 2: Classification Agent** — Calls `classify_ticket()` and `detect_sentiment()` to assign Category, Priority, Sentiment, and Confidence Score.
3. **Agent 3: Knowledge Retrieval Agent** — Calls `search_knowledge_base()` and `get_support_policy()` against SQLite `knowledge_documents` using TF-IDF + tag/category ranking.
4. **Agent 4: Response Generation Agent** — Calls `generate_reply()` (or OpenAI with strict grounding prompt) using only retrieved KB/policy snippets and asking for missing details.
5. **Agent 5: Quality and Escalation Agent** — Calls `validate_response()` and `recommend_escalation()` to verify grounding, detect unsupported/prohibited claims, flag low confidence (`< 0.70`), and recommend escalation.

## 5. Database Schema (7 Tables)
- `tickets`: Core ticket metadata, status, priority, category, escalation flag, internal notes.
- `ticket_analysis`: Structured Agent 1, 2, and 5 outputs, confidence, injection flags, latency.
- `generated_responses`: Draft, edited, and final replies, grounding score, sources, approval status.
- `knowledge_documents`: Support KB articles and official policies (`is_policy`).
- `approval_history`: Full human-in-the-loop audit trail (`approve`, `reject`, `edit`, `escalate`, `override_priority`, `override_category`, `add_note`).
- `evaluation_results`: Benchmark metrics (`accuracy`, `precision`, `recall`, `F1`, `grounding_rate`) and per-case JSON results.
- `agent_execution_logs`: Step-by-step agent execution traces and tool call logs.
