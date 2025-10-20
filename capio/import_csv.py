from __future__ import annotations
# isort: skip_file

import json
from pathlib import Path

import pandas as pd

from core.event_clock import now_iso
from models.enums import EventType
from models.events import Event
from models.events import EventMetadata


REQUIRED_EVENT_COLUMNS = [
    "event_id",
    "event_type",
    "payload_json",
    "source_doc_hash",
    "created_by",
    # created_at optional; fill with now if missing
]


def _validate_columns(df: pd.DataFrame, required: list[str]) -> None:
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def import_events_csv(path: Path) -> list[Event]:
    """Import events from a CSV file.

    Expected columns: event_id,event_type,payload_json,source_doc_hash,created_by,[created_at]
    """
    df = pd.read_csv(path)
    _validate_columns(df, REQUIRED_EVENT_COLUMNS)
    events: list[Event] = []
    for _, row in df.iterrows():
        payload = json.loads(row["payload_json"]) if pd.notna(row["payload_json"]) else {}
        created_at = row.get("created_at") if "created_at" in df.columns else None
        meta = EventMetadata(
            source_doc_hash=str(row["source_doc_hash"]),
            created_by=str(row["created_by"]),
            created_at=str(created_at or now_iso()),
            event_clock_iso=str(created_at or now_iso()),
            event_clock_seq=0,
        )
        ev = Event(
            event_id=str(row["event_id"]),
            event_type=EventType(str(row["event_type"])),
            payload=payload,
            meta=meta,
            version=1,
        )
        events.append(ev)
    return events

