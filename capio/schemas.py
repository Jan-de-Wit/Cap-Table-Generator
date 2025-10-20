from __future__ import annotations

# Draft JSON schema-like dicts for validation (Phase 1 stubs)

EVENT_SCHEMA_V1 = {
    "type": "object",
    "required": ["event_id", "event_type", "payload", "meta", "version"],
    "properties": {
        "event_id": {"type": "string"},
        "event_type": {"type": "string"},
        "payload": {"type": "object"},
        "meta": {
            "type": "object",
            "required": [
                "source_doc_hash",
                "created_by",
                "created_at",
                "event_clock_iso",
                "event_clock_seq",
            ],
        },
        "version": {"type": "integer", "minimum": 1},
    },
}

SNAPSHOT_SCHEMA_V1 = {
    "type": "object",
    "required": ["version", "as_of_events", "reproducibility_hash"],
}

