"""
Mocked ERP/SAP-style client.

Stands in for the real SAP Business One (DI API) integration: same shape
(create a document, get back a doc number, handle transient failures with
retry + backoff) but talking to nothing but an in-memory list.
"""

import random
import time


class TransientERPError(Exception):
    """Simulates a dropped connection / lock-table-busy style error."""


class MockERPClient:
    def __init__(self, failure_rate: float = 0.2, max_retries: int = 3):
        self._failure_rate = failure_rate
        self._max_retries = max_retries
        self._created_docs = []

    def _attempt_create(self, customer_email: str, item_codes: list, quantities: list) -> int:
        if random.random() < self._failure_rate:
            raise TransientERPError("simulated: ERP temporarily unavailable")
        doc_entry = 1000 + len(self._created_docs)
        self._created_docs.append(
            {"doc_entry": doc_entry, "customer": customer_email, "items": list(zip(item_codes, quantities))}
        )
        return doc_entry

    def create_quote(self, customer_email: str, item_codes: list, quantities: list) -> int:
        """Create a quote document, retrying transient failures with backoff."""
        last_error = None
        for attempt in range(1, self._max_retries + 1):
            try:
                return self._attempt_create(customer_email, item_codes, quantities)
            except TransientERPError as exc:
                last_error = exc
                time.sleep(0.05 * attempt)
        raise last_error
