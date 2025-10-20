from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable
from dataclasses import asdict
from pathlib import Path

from models.enums import EventType
from models.events import Event
from models.events import EventEnvelope
from models.events import EventMetadata


class JsonEventStore:
    """Append-only JSON event store (filesystem-backed)."""

    def __init__(self, file_path: Path) -> None:
        self._path = file_path
        if not self._path.exists():
            self._path.write_text("[]")

    def append(self, events: Iterable[Event]) -> list[EventEnvelope]:
        envelopes: list[EventEnvelope] = []
        for ev in events:
            blob = json.dumps(asdict(ev), sort_keys=True, separators=(",", ":")).encode("utf-8")
            h = hashlib.sha256(blob).hexdigest()
            envelopes.append(EventEnvelope(event=ev, hash=h))

        existing = json.loads(self._path.read_text())
        existing.extend([asdict(e) for e in envelopes])
        self._path.write_text(json.dumps(existing, indent=2, sort_keys=True))
        return envelopes

    def read_all(self) -> list[EventEnvelope]:
        data = json.loads(self._path.read_text())
        # Lightweight re-hydration without strict typing for now
        result: list[EventEnvelope] = []
        for item in data:
            event_dict = item["event"]
            # Reconstruct typed fields
            if not isinstance(event_dict.get("event_type"), EventType):
                event_dict["event_type"] = EventType(event_dict.get("event_type", ""))
            meta_dict = event_dict.get("meta", {})
            meta = EventMetadata(
                source_doc_hash=meta_dict.get("source_doc_hash", ""),
                created_by=meta_dict.get("created_by", ""),
                created_at=meta_dict.get("created_at", ""),
                event_clock_iso=meta_dict.get("event_clock_iso", ""),
                event_clock_seq=int(meta_dict.get("event_clock_seq", 0)),
            )
            event = Event(
                event_id=event_dict.get("event_id", ""),
                event_type=event_dict["event_type"],
                payload=event_dict.get("payload", {}),
                meta=meta,
                version=int(event_dict.get("version", 1)),
            )
            envelope = EventEnvelope(
                event=event,
                hash=item["hash"],
                tags=item.get("tags", {}),
            )
            result.append(envelope)
        return result

