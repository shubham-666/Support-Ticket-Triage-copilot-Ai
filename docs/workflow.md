# Multi-Agent Workflow & Tool Calling

## 1. Controlled State Machine

```mermaid
stateDiagram-v2
    [*] --> init
    init --> understanding: Agent 1 (Understanding + Injection Check)
    understanding --> classification: Agent 2 (classify_ticket + detect_sentiment)
    classification --> knowledge_retrieval: Agent 3 (search_knowledge_base + get_support_policy)
    knowledge_retrieval --> response_generation: Agent 4 (generate_reply)
    response_generation --> quality_and_escalation: Agent 5 (validate_response + recommend_escalation)
    quality_and_escalation --> completed: Persist to SQLite (Status = in_review)
    completed --> [*]
```

## 2. Agent Tools (`backend/app/tools/agent_tools.py`)
Every tool has typed inputs/outputs, execution timing (`duration_ms`), and error handling:

1. `classify_ticket(subject, message, actual_issue)` -> `{category, priority, confidence_score, reasoning}`
2. `detect_sentiment(subject, message)` -> `{sentiment, sentiment_score}`
3. `search_knowledge_base(db, query, category, top_k)` -> `List[RetrievedKnowledgeSource]`
4. `get_support_policy(db, category)` -> `List[RetrievedKnowledgeSource]`
5. `generate_reply(customer_name, actual_issue, missing_info, sources, policies, sentiment, category)` -> `{draft_reply, used_sources, asks_for_missing_info}`
6. `validate_response(draft_reply, sources, policies, missing_info, confidence_score)` -> `{validation_passed, grounding_score, unsupported_claims, validation_notes}`
7. `recommend_escalation(category, priority, sentiment, confidence_score, prompt_injection_detected, message, confidence_threshold)` -> `{escalation_recommended, escalation_reason, low_confidence_flag}`

## 3. Human-in-the-Loop (HITL)
AI agents **never** automatically send emails, issue refunds, or modify customer accounts. After `completed`, the ticket enters `in_review` and requires a human support agent to:
- **Approve** (or **Edit** and **Approve**) the reply
- **Reject** the draft
- **Escalate** to a specialist
- **Override** AI-assigned Priority or Category
- **Add Internal Notes**
All actions are recorded in `approval_history`.
