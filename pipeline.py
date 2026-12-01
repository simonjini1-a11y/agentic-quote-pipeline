"""
Orchestrates one end-to-end run: parse -> dedup -> confidence routing -> ERP
create -> log. This is the piece that turns individually simple steps into
something you can actually leave running unattended.
"""

from dataclasses import dataclass

from parser import parse_request
from duplicate_cache import DuplicateCache
from erp_client import MockERPClient, TransientERPError
from logger import log_event, alert

CONFIDENCE_THRESHOLD = 0.8


@dataclass
class PipelineResult:
    status: str
    doc_entry: int = None
    reason: str = ""


class QuotePipeline:
    def __init__(self):
        self._cache = DuplicateCache()
        self._erp = MockERPClient()

    def process_request(self, sender_email: str, body_text: str) -> PipelineResult:
        parsed = parse_request(sender_email, body_text)
        log_event(
            "parsed",
            sender=sender_email,
            items=list(zip(parsed.item_codes, parsed.quantities)),
            confidence=parsed.confidence,
        )

        if parsed.confidence < CONFIDENCE_THRESHOLD:
            log_event("routed_to_review", sender=sender_email, confidence=parsed.confidence)
            return PipelineResult(status="needs_review", reason=f"confidence {parsed.confidence:.2f} below threshold")

        if self._cache.is_duplicate(sender_email, parsed.item_codes, parsed.quantities):
            log_event("skipped_duplicate", sender=sender_email)
            return PipelineResult(status="duplicate", reason="identical request seen within dedup window")

        try:
            doc_entry = self._erp.create_quote(sender_email, parsed.item_codes, parsed.quantities)
        except TransientERPError as exc:
            alert(f"ERP create_quote failed after retries for {sender_email}: {exc}")
            return PipelineResult(status="failed", reason=str(exc))

        self._cache.mark_seen(sender_email, parsed.item_codes, parsed.quantities)
        log_event("quote_created", sender=sender_email, doc_entry=doc_entry)
        return PipelineResult(status="created", doc_entry=doc_entry)
