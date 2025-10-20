from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from typing import Any

from models.enums import EventType


@dataclass(frozen=True)
class EventMetadata:
    source_doc_hash: str
    created_by: str
    created_at: str  # ISO timestamp (UTC)
    event_clock_iso: str
    event_clock_seq: int


@dataclass(frozen=True)
class Event:
    event_id: str
    event_type: EventType
    payload: dict[str, Any]
    meta: EventMetadata
    version: int = 1


@dataclass(frozen=True)
class EventEnvelope:
    event: Event
    hash: str  # hash of event for integrity
    tags: dict[str, str] = field(default_factory=dict)

