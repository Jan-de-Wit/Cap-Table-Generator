from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from dataclasses import field
from typing import Any

from core.config import PolicyConfig
from core.config import config_fingerprint
from models.events import EventEnvelope


@dataclass(frozen=True)
class LedgerSnapshot:
    version: int
    as_of_events: int
    reproducibility_hash: str
    data: dict[str, Any] = field(default_factory=dict)


def reduce_to_snapshot(events: list[EventEnvelope], config: PolicyConfig) -> LedgerSnapshot:
    """Deterministic snapshot from events and policy config.

    For Phase 1, this returns a minimal structure and a stable hash.
    """
    # Phase 1: simple engine — just count instruments/holders when present later
    data: dict[str, Any] = {"num_events": len(events)}
    # Build reproducibility hash from serialized events + config fingerprint
    events_blob = json.dumps([e.hash for e in events], sort_keys=True).encode("utf-8")
    cfg_blob = config_fingerprint(config).encode("utf-8")
    h = hashlib.sha256()
    h.update(events_blob)
    h.update(cfg_blob)
    return LedgerSnapshot(
        version=1,
        as_of_events=len(events),
        reproducibility_hash=h.hexdigest(),
        data=data,
    )

