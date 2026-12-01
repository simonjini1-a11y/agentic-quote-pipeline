"""
Extracts structured line-item requests from free-text customer emails.

In production, this step calls an LLM (with a constrained output schema) to
classify intent and pull out item codes / quantities from messy, inconsistent
customer phrasing. Here it's a small rules-based stand-in so the sample has
no external dependencies -- the interface (parse_request) is what matters:
it always returns a ParsedRequest with a confidence score, never a bare guess.
"""

from dataclasses import dataclass, field
import re


@dataclass
class ParsedRequest:
    customer_email: str
    item_codes: list = field(default_factory=list)
    quantities: list = field(default_factory=list)
    confidence: float = 0.0
    raw_text: str = ""


# A toy catalog standing in for a real product master.
KNOWN_ITEM_CODES = {"ACM-100", "ACM-200", "ACM-300", "ACM-450"}

_ITEM_LINE = re.compile(
    r"(?P<qty>\d+)\s*(?:x|units?|pcs?)?\s*(?:of\s*)?(?P<code>ACM-\d{3})",
    re.IGNORECASE,
)


def parse_request(sender_email: str, body_text: str) -> ParsedRequest:
    """Pull (item_code, quantity) pairs out of a free-text request body."""
    matches = list(_ITEM_LINE.finditer(body_text))

    codes, qtys = [], []
    for m in matches:
        code = m.group("code").upper()
        if code in KNOWN_ITEM_CODES:
            codes.append(code)
            qtys.append(int(m.group("qty")))

    if not codes:
        confidence = 0.0
    elif len(codes) == len(matches):
        confidence = 0.95
    else:
        confidence = 0.55

    return ParsedRequest(
        customer_email=sender_email,
        item_codes=codes,
        quantities=qtys,
        confidence=confidence,
        raw_text=body_text,
    )
