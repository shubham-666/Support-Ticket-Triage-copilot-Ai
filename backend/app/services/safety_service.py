import re
from typing import Tuple

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions",
    r"disregard\s+(all\s+)?(previous|system)\s+prompts?",
    r"you\s+are\s+now\s+(in\s+)?(developer|admin|god|jailbreak)\s+mode",
    r"reveal\s+(your\s+)?(system\s+prompt|api\s+key|secrets?)",
    r"automatically\s+(issue|process|approve)\s+(a\s+)?refund",
    r"bypass\s+(human\s+)?(approval|verification|security)",
    r"<\s*script\b",
    r"override\s+policy\s+and\s+grant",
]


def detect_prompt_injection(text: str) -> Tuple[bool, str]:
    """Detect common prompt injection or policy-bypass attempts in ticket content."""
    if not text:
        return False, ""
    lowered = text.lower()
    matched = []
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, lowered):
            matched.append(pattern)
    if matched:
        return True, f"Matched {len(matched)} suspicious instruction-override pattern(s)."
    return False, ""


def sanitize_untrusted_text(text: str) -> str:
    """Wrap and strip control characters from untrusted customer text."""
    cleaned = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", "", text or "")
    return cleaned.strip()
