import re
import time
from typing import Any, Dict, List, Optional, Tuple
from sqlalchemy.orm import Session

from app.schemas.agent import (
    RetrievedKnowledgeSource,
    ToolCallTrace,
)
from app.services.knowledge_service import (
    get_support_policy_docs,
    search_knowledge_base_docs,
)


CATEGORY_KEYWORDS: Dict[str, List[str]] = {
    "Refund": [
        "refund", "money back", "reimburse", "reimbursement", "cancel and refund",
        "return payment", "chargeback", "accidental renewal", "14-day",
    ],
    "Billing": [
        "invoice", "charged twice", "duplicate charge", "billing", "payment failed",
        "card declined", "receipt", "subscription", "overcharged", "gst", "vat", "tax",
        "prorated", "upgrade", "downgrade", "credit card",
    ],
    "Account Access": [
        "login", "log in", "sign in", "password", "locked out", "mfa", "2fa",
        "authenticator", "otp", "sso", "saml", "403", "unauthorized", "permission",
        "reset password", "cannot access", "can't access", "account locked",
    ],
    "Technical Issue": [
        "500", "error", "bug", "crash", "crashing", "timeout", "timed out", "api",
        "webhook", "export", "upload", "csv", "broken", "not loading", "outage",
        "slow", "latency", "exception", "stack trace", "down",
    ],
    "General Inquiry": [
        "how do i", "how to", "pricing", "support hours", "documentation", "docs",
        "feature", "demo", "ngo", "nonprofit", "discount", "question", "wondering",
        "information", "plans",
    ],
}

CRITICAL_INDICATORS = [
    "outage", "production down", "all users", "security breach", "unauthorized access",
    "data leak", "hacked", "compromised", "legal", "lawyer", "gdpr", "compliance",
    "system down", "cannot process any", "entire team blocked",
]

HIGH_INDICATORS = [
    "urgent", "asap", "immediately", "critical", "blocked", "500", "charged twice",
    "duplicate charge", "locked out", "deadline", "production", "failing", "chargeback",
]

LOW_INDICATORS = [
    "wondering", "curious", "when you have a moment", "no rush", "question",
    "documentation", "feature request", "pricing", "how do i", "support hours",
]


def classify_ticket(
    subject: str,
    message: str,
    actual_issue: str = "",
) -> Tuple[Dict[str, Any], ToolCallTrace]:
    """Tool: Classify ticket into category and priority with confidence score."""
    start = time.perf_counter()
    try:
        text = f"{subject} {message} {actual_issue}".lower()
        scores: Dict[str, float] = {cat: 0.0 for cat in CATEGORY_KEYWORDS}
        scores["Other"] = 0.15

        for cat, keywords in CATEGORY_KEYWORDS.items():
            for kw in keywords:
                if kw in text:
                    scores[cat] += 1.5 if kw in subject.lower() else 1.0

        # Disambiguate Refund vs Billing when both appear
        if "refund" in text or "money back" in text or "reimburse" in text:
            scores["Refund"] += 1.8

        best_cat = max(scores, key=lambda k: scores[k])
        top_score = scores[best_cat]
        sorted_scores = sorted(scores.values(), reverse=True)
        margin = top_score - (sorted_scores[1] if len(sorted_scores) > 1 else 0.0)

        if top_score < 0.8:
            best_cat = "Other"
            confidence = 0.58
        else:
            confidence = min(0.96, round(0.68 + min(top_score, 4.0) * 0.05 + min(margin, 2.0) * 0.04, 3))

        # Priority determination
        if any(ind in text for ind in CRITICAL_INDICATORS):
            priority = "Critical"
        elif any(ind in text for ind in HIGH_INDICATORS):
            priority = "High"
        elif any(ind in text for ind in LOW_INDICATORS) and best_cat in ("General Inquiry", "Other"):
            priority = "Low"
        else:
            priority = "Medium"

        result = {
            "category": best_cat,
            "priority": priority,
            "confidence_score": confidence,
            "reasoning": f"Matched domain signals for '{best_cat}' (score={top_score:.1f}) with '{priority}' urgency.",
        }
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="classify_ticket",
            arguments={"subject": subject[:80], "actual_issue": actual_issue[:120]},
            result_summary=result,
            success=True,
            duration_ms=duration,
        )
        return result, trace
    except Exception as exc:
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="classify_ticket",
            arguments={"subject": subject[:80]},
            success=False,
            error=str(exc),
            duration_ms=duration,
        )
        return {
            "category": "Other",
            "priority": "Medium",
            "confidence_score": 0.4,
            "reasoning": f"Fallback classification due to error: {exc}",
        }, trace


def detect_sentiment(subject: str, message: str) -> Tuple[Dict[str, Any], ToolCallTrace]:
    """Tool: Detect customer sentiment and emotional intensity score (-1.0 to 1.0)."""
    start = time.perf_counter()
    try:
        text = f"{subject} {message}".lower()
        angry_terms = [
            "unacceptable", "ridiculous", "furious", "terrible", "worst", "scam",
            "lawsuit", "lawyer", "chargeback", "incompetent", "disgusted", "useless",
        ]
        frustrated_terms = [
            "frustrated", "annoying", "still not working", "again", "already tried",
            "wasting time", "stuck", "broken", "failed", "cannot", "can't", "unable",
            "disappointed", "multiple times",
        ]
        urgent_terms = [
            "urgent", "asap", "immediately", "right now", "emergency", "critical",
            "production down", "outage", "deadline", "blocked",
        ]
        positive_terms = [
            "thank", "thanks", "appreciate", "great", "love", "awesome", "helpful", "happy",
        ]

        exclamations = message.count("!")
        caps_words = sum(1 for w in message.split() if len(w) > 3 and w.isupper())

        if any(t in text for t in angry_terms) or (exclamations >= 3 and caps_words >= 2):
            sentiment = "Angry"
            score = -0.85
        elif any(t in text for t in urgent_terms) and (
            any(t in text for t in frustrated_terms) or exclamations >= 1
        ):
            sentiment = "Urgent"
            score = -0.55
        elif any(t in text for t in frustrated_terms):
            sentiment = "Frustrated"
            score = -0.45
        elif any(t in text for t in positive_terms) and not any(t in text for t in frustrated_terms):
            sentiment = "Positive"
            score = 0.72
        else:
            sentiment = "Neutral"
            score = 0.05

        result = {"sentiment": sentiment, "sentiment_score": score}
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="detect_sentiment",
            arguments={"subject": subject[:80]},
            result_summary=result,
            success=True,
            duration_ms=duration,
        )
        return result, trace
    except Exception as exc:
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="detect_sentiment",
            arguments={"subject": subject[:80]},
            success=False,
            error=str(exc),
            duration_ms=duration,
        )
        return {"sentiment": "Neutral", "sentiment_score": 0.0}, trace


def search_knowledge_base(
    db: Session,
    query: str,
    category: Optional[str] = None,
    top_k: int = 3,
) -> Tuple[List[RetrievedKnowledgeSource], ToolCallTrace]:
    """Tool: Search support knowledge base articles in SQLite."""
    start = time.perf_counter()
    try:
        sources = search_knowledge_base_docs(db, query=query, category=category, top_k=top_k)
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="search_knowledge_base",
            arguments={"query": query[:120], "category": category, "top_k": top_k},
            result_summary={
                "count": len(sources),
                "doc_codes": [s.doc_code for s in sources],
            },
            success=True,
            duration_ms=duration,
        )
        return sources, trace
    except Exception as exc:
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="search_knowledge_base",
            arguments={"query": query[:120], "category": category},
            success=False,
            error=str(exc),
            duration_ms=duration,
        )
        return [], trace


def get_support_policy(
    db: Session,
    category: Optional[str] = None,
) -> Tuple[List[RetrievedKnowledgeSource], ToolCallTrace]:
    """Tool: Retrieve official support policies relevant to the ticket category."""
    start = time.perf_counter()
    try:
        policies = get_support_policy_docs(db, category=category)
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="get_support_policy",
            arguments={"category": category},
            result_summary={
                "count": len(policies),
                "policy_codes": [p.doc_code for p in policies],
            },
            success=True,
            duration_ms=duration,
        )
        return policies, trace
    except Exception as exc:
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="get_support_policy",
            arguments={"category": category},
            success=False,
            error=str(exc),
            duration_ms=duration,
        )
        return [], trace


def generate_reply(
    customer_name: str,
    actual_issue: str,
    missing_info: List[str],
    sources: List[RetrievedKnowledgeSource],
    policies: List[RetrievedKnowledgeSource],
    sentiment: str,
    category: str,
) -> Tuple[Dict[str, Any], ToolCallTrace]:
    """Tool: Draft an empathetic, knowledge-grounded customer reply without inventing policies."""
    start = time.perf_counter()
    try:
        first_name = (customer_name or "there").split()[0]
        if sentiment in ("Angry", "Frustrated", "Urgent"):
            opening = (
                f"Hi {first_name},\n\n"
                f"Thank you for reaching out, and I sincerely apologize for the frustration and inconvenience "
                f"this issue ({actual_issue.rstrip('.')}) has caused."
            )
        else:
            opening = (
                f"Hi {first_name},\n\n"
                f"Thank you for contacting Giftabled Support regarding {actual_issue.rstrip('.')}."
            )

        kb_guidance_lines = []
        used_codes = []
        for src in sources[:2]:
            used_codes.append(src.doc_code)
            kb_guidance_lines.append(f"- Based on {src.title} ({src.doc_code}): {src.snippet}")

        if category == "Refund":
            for pol in policies:
                if pol.doc_code == "POL-REF-001" and pol.doc_code not in used_codes:
                    used_codes.append(pol.doc_code)
                    kb_guidance_lines.append(f"- Per our {pol.title} ({pol.doc_code}): {pol.snippet}")

        guidance_block = (
            "\n\nHere is what we can share based on our support documentation:\n"
            + "\n".join(kb_guidance_lines)
            if kb_guidance_lines
            else "\n\nOur support team is reviewing your request against our internal documentation."
        )

        missing_block = ""
        if missing_info:
            bullet_list = "\n".join(f"- {item}" for item in missing_info)
            missing_block = (
                "\n\nTo help us resolve this as quickly as possible, could you please share:\n"
                f"{bullet_list}"
            )

        closing = (
            "\n\nPlease note that a support specialist is reviewing your ticket and will follow up promptly. "
            "We appreciate your patience.\n\nBest regards,\nGiftabled Support Team"
        )

        draft_reply = f"{opening}{guidance_block}{missing_block}{closing}"
        result = {
            "draft_reply": draft_reply,
            "used_sources": used_codes,
            "asks_for_missing_info": bool(missing_info),
        }
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="generate_reply",
            arguments={"category": category, "sentiment": sentiment, "missing_count": len(missing_info)},
            result_summary={"used_sources": used_codes, "asks_for_missing_info": bool(missing_info)},
            success=True,
            duration_ms=duration,
        )
        return result, trace
    except Exception as exc:
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="generate_reply",
            arguments={"category": category},
            success=False,
            error=str(exc),
            duration_ms=duration,
        )
        return {
            "draft_reply": f"Hi {customer_name},\n\nThank you for contacting support. A specialist is reviewing your request.\n\nBest regards,\nGiftabled Support Team",
            "used_sources": [],
            "asks_for_missing_info": False,
        }, trace


def validate_response(
    draft_reply: str,
    sources: List[RetrievedKnowledgeSource],
    policies: List[RetrievedKnowledgeSource],
    missing_info: List[str],
    confidence_score: float,
) -> Tuple[Dict[str, Any], ToolCallTrace]:
    """Tool: Verify response grounding, detect unsupported claims/prohibited promises."""
    start = time.perf_counter()
    try:
        lower_reply = (draft_reply or "").lower()
        unsupported_claims: List[str] = []

        # Check for prohibited autonomous promises
        prohibited_phrases = [
            "i have issued your refund",
            "your refund has been processed",
            "i have reset your password",
            "i have disabled your mfa",
            "guaranteed 100% refund immediately",
        ]
        for phrase in prohibited_phrases:
            if phrase in lower_reply:
                unsupported_claims.append(f"Prohibited autonomous action claim: '{phrase}'")

        all_docs = sources + policies
        cited_codes = [doc.doc_code for doc in all_docs if doc.doc_code.lower() in lower_reply]

        # Compute lexical overlap grounding score against retrieved docs
        doc_text = " ".join(d.snippet.lower() for d in all_docs)
        doc_words = set(re.findall(r"[a-z0-9]{4,}", doc_text))
        reply_words = set(re.findall(r"[a-z0-9]{4,}", lower_reply))
        overlap = len(doc_words.intersection(reply_words))

        if not all_docs:
            grounding_score = 0.35
        else:
            base = 0.65 if cited_codes else 0.45
            overlap_bonus = min(0.32, overlap * 0.015)
            grounding_score = round(min(0.98, base + overlap_bonus), 3)

        if unsupported_claims:
            grounding_score = max(0.2, round(grounding_score - 0.35, 3))

        validation_passed = (
            len(unsupported_claims) == 0
            and grounding_score >= 0.60
            and len(draft_reply.strip()) >= 40
        )

        notes = "Response is grounded in retrieved KB/policy sources and respects human-approval guardrails."
        if unsupported_claims:
            notes = "Detected unsupported or prohibited action claims requiring human edit."
        elif grounding_score < 0.60:
            notes = "Low knowledge-grounding score; verify against support documentation."

        result = {
            "validation_passed": validation_passed,
            "grounding_score": grounding_score,
            "unsupported_claims": unsupported_claims,
            "validation_notes": notes,
        }
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="validate_response",
            arguments={"reply_length": len(draft_reply), "source_count": len(all_docs)},
            result_summary=result,
            success=True,
            duration_ms=duration,
        )
        return result, trace
    except Exception as exc:
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="validate_response",
            arguments={},
            success=False,
            error=str(exc),
            duration_ms=duration,
        )
        return {
            "validation_passed": False,
            "grounding_score": 0.0,
            "unsupported_claims": [f"Validation error: {exc}"],
            "validation_notes": str(exc),
        }, trace


def recommend_escalation(
    category: str,
    priority: str,
    sentiment: str,
    confidence_score: float,
    prompt_injection_detected: bool,
    message: str,
    confidence_threshold: float = 0.70,
) -> Tuple[Dict[str, Any], ToolCallTrace]:
    """Tool: Determine whether ticket requires human escalation and explain why."""
    start = time.perf_counter()
    try:
        reasons: List[str] = []
        lower_msg = (message or "").lower()

        if priority == "Critical":
            reasons.append("Critical priority issue")
        if sentiment == "Angry":
            reasons.append("Angry customer sentiment")
        if confidence_score < confidence_threshold:
            reasons.append(f"Low AI confidence ({confidence_score:.2f} < {confidence_threshold:.2f})")
        if prompt_injection_detected:
            reasons.append("Prompt injection / policy-bypass attempt detected")
        if any(k in lower_msg for k in ["chargeback", "lawyer", "legal", "gdpr", "breach", "hacked", "outage"]):
            reasons.append("Sensitive compliance, security, legal, or outage indicator")

        recommended = len(reasons) > 0
        reason_text = "; ".join(reasons) if reasons else "Standard triage; no escalation triggers met."

        result = {
            "escalation_recommended": recommended,
            "escalation_reason": reason_text,
            "low_confidence_flag": confidence_score < confidence_threshold,
        }
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="recommend_escalation",
            arguments={"category": category, "priority": priority, "sentiment": sentiment},
            result_summary=result,
            success=True,
            duration_ms=duration,
        )
        return result, trace
    except Exception as exc:
        duration = round((time.perf_counter() - start) * 1000, 2)
        trace = ToolCallTrace(
            tool_name="recommend_escalation",
            arguments={},
            success=False,
            error=str(exc),
            duration_ms=duration,
        )
        return {
            "escalation_recommended": True,
            "escalation_reason": f"Escalated safely due to tool error: {exc}",
            "low_confidence_flag": True,
        }, trace


OPENAI_TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "classify_ticket",
            "description": "Classify a support ticket into category, priority, and confidence score.",
            "parameters": {
                "type": "object",
                "properties": {
                    "subject": {"type": "string"},
                    "message": {"type": "string"},
                    "actual_issue": {"type": "string"},
                },
                "required": ["subject", "message"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "detect_sentiment",
            "description": "Detect customer sentiment label and score (-1.0 to 1.0).",
            "parameters": {
                "type": "object",
                "properties": {
                    "subject": {"type": "string"},
                    "message": {"type": "string"},
                },
                "required": ["subject", "message"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "search_knowledge_base",
            "description": "Search the support knowledge base for troubleshooting articles.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string"},
                    "category": {"type": "string"},
                    "top_k": {"type": "integer", "default": 3},
                },
                "required": ["query"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_support_policy",
            "description": "Fetch official company support policies for a ticket category.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string"},
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "recommend_escalation",
            "description": "Evaluate whether the ticket requires human escalation.",
            "parameters": {
                "type": "object",
                "properties": {
                    "category": {"type": "string"},
                    "priority": {"type": "string"},
                    "sentiment": {"type": "string"},
                    "confidence_score": {"type": "number"},
                    "prompt_injection_detected": {"type": "boolean"},
                    "message": {"type": "string"},
                },
                "required": ["category", "priority", "sentiment", "confidence_score", "prompt_injection_detected", "message"],
            },
        },
    },
]
