from __future__ import annotations

import hashlib
from dataclasses import dataclass
from datetime import datetime
from datetime import timezone


@dataclass(frozen=True)
class EventClock:
    """Monotonic event clock for append-only event store.

    Combines wall-clock timestamp (UTC ISO8601) with a per-process sequence to
    ensure ordering for events created in the same instant.
    """

    iso_timestamp: str  # e.g., 2025-10-20T12:34:56.789012+00:00
    sequence: int


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="microseconds") + "+00:00"


def next_clock(previous: EventClock | None) -> EventClock:
    ts = now_iso() if previous is None else previous.iso_timestamp
    seq = 0 if previous is None else previous.sequence + 1
    return EventClock(iso_timestamp=ts, sequence=seq)


@dataclass(frozen=True)
class SnapshotVersion:
    """Immutable snapshot identity and reproducibility hash."""

    version_id: str
    reproducibility_hash: str


def compute_snapshot_hash(*, events_blob: bytes, config_blob: bytes) -> str:
    """Hash of events plus config fingerprint for determinism checks."""
    h = hashlib.sha256()
    h.update(events_blob)
    h.update(config_blob)
    return h.hexdigest()
