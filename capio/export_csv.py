from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path

import pandas as pd

from core.state import LedgerSnapshot
from models.events import EventEnvelope


def export_events_csv(envelopes: Iterable[EventEnvelope], path: Path) -> None:
    rows = []
    for env in envelopes:
        e = env.event
        rows.append(
            {
                "event_id": e.event_id,
                "event_type": e.event_type.value,
                "payload_json": str(e.payload),
                "source_doc_hash": e.meta.source_doc_hash,
                "created_by": e.meta.created_by,
                "created_at": e.meta.created_at,
                "hash": env.hash,
            }
        )
    pd.DataFrame(rows).to_csv(path, index=False)


def export_snapshot_csv(snapshot: LedgerSnapshot, path: Path) -> None:
    df = pd.DataFrame(
        [
            {
                "version": snapshot.version,
                "as_of_events": snapshot.as_of_events,
                "reproducibility_hash": snapshot.reproducibility_hash,
            }
        ]
    )
    df.to_csv(path, index=False)

