"""
Minimal structured run-logger + alert hook.

Production version writes to a persistent log file and pushes failures to a
chat webhook; this version just prints, with the same call shape, so the
pipeline code reads the same either way.
"""

from datetime import datetime, timezone


def log_event(event: str, **fields) -> None:
    ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
    extras = " ".join(f"{k}={v!r}" for k, v in fields.items())
    print(f"[{ts}] {event} {extras}")


def alert(message: str) -> None:
    log_event("ALERT", message=message)
