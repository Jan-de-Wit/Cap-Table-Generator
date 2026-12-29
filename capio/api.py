from __future__ import annotations
# isort: skip_file

import json
from pathlib import Path
from typing import Any

import pandas as pd

from models.events import Event
from models.events import EventEnvelope
from models.events import EventMetadata
from capio.validation import validate_events, ValidationError


def load_events_from_json(json_path: Path) -> list[EventEnvelope]:
    """Load events from JSON file and return as EventEnvelope objects."""
    with open(json_path, 'r') as f:
        data = json.load(f)
    
    envelopes = []
    for item in data:
        event_data = item['event']
        meta_data = event_data['meta']
        
        # Create EventMetadata
        meta = EventMetadata(
            source_doc_hash=meta_data.get('source_doc_hash', ''),
            created_by=meta_data.get('created_by', ''),
            created_at=meta_data.get('created_at', ''),
            event_clock_iso=meta_data.get('event_clock_iso', ''),
            event_clock_seq=meta_data.get('event_clock_seq', 0)
        )
        
        # Create Event
        event = Event(
            event_id=event_data['event_id'],
            event_type=event_data['event_type'],
            payload=event_data['payload'],
            meta=meta,
            version=event_data.get('version', 1)
        )
        
        # Create EventEnvelope
        envelope = EventEnvelope(
            event=event,
            hash=item.get('hash', ''),
            tags=item.get('tags', {})
        )
        
        envelopes.append(envelope)
    
    return envelopes


def get_events(json_path: Path) -> list[EventEnvelope]:
    """Get events from JSON file with validation."""
    envelopes = load_events_from_json(json_path)
    
    # Convert to DataFrame for validation
    events_df = pd.DataFrame([
        {
            "event_id": e.event.event_id,
            "event_type": getattr(e.event.event_type, "value", e.event.event_type),
            "payload": e.event.payload,
            "created_at": e.event.meta.created_at,
            "created_by": e.event.meta.created_by,
            "event_clock_seq": e.event.meta.event_clock_seq,
        }
        for e in envelopes
    ])
    
    # Validate events
    is_valid, errors = validate_events(events_df)
    if not is_valid:
        error_msg = "Event validation failed:\n" + "\n".join(errors)
        raise ValidationError(error_msg)
    
    return envelopes


def get_snapshot(json_path: Path) -> dict[str, Any]:
    """Get a simple snapshot of the events (for compatibility)."""
    events = get_events(json_path)
    return {
        "version": 1,
        "as_of_events": len(events),
        "repro_hash": f"snapshot_{len(events)}"
    }