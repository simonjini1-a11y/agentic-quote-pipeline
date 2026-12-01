"""
Tracks recently processed requests so the same email (forwarded twice,
or re-sent by a confused customer) doesn't create a duplicate order.

In production this is backed by a small local store that survives between
scheduled runs; here it's an in-memory dict, which is enough to show the
dedup key design -- the part that actually matters.
"""

import time


class DuplicateCache:
    def __init__(self, window_seconds: int = 3600):
        self._seen = {}
        self._window = window_seconds

    @staticmethod
    def _key(customer_email: str, item_codes: list, quantities: list) -> str:
        pairs = sorted(zip(item_codes, quantities))
        return f"{customer_email.lower()}::{pairs}"

    def is_duplicate(self, customer_email: str, item_codes: list, quantities: list) -> bool:
        key = self._key(customer_email, item_codes, quantities)
        last_seen = self._seen.get(key)
        return last_seen is not None and (time.time() - last_seen) < self._window

    def mark_seen(self, customer_email: str, item_codes: list, quantities: list) -> None:
        key = self._key(customer_email, item_codes, quantities)
        self._seen[key] = time.time()
