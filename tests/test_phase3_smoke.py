from __future__ import annotations
# isort: skip_file

from pathlib import Path

import pandas as pd

from core.auth import Principal
from core.auth import Role
from core.config import PolicyConfig
from capio.api import export_all_to_csv
from capio.api import get_snapshot
from capio.api import import_events_from_csv


def test_import_export_roundtrip(tmp_path: Path) -> None:
    store_path = tmp_path / "events.json"
    csv_path = tmp_path / "in_events.csv"
    out_dir = tmp_path / "out"

    # Prepare a CSV of two events
    df = pd.DataFrame(
        [
            {
                "event_id": "e1",
                "event_type": "RoundClose",
                "payload_json": "{}",
                "source_doc_hash": "h1",
                "created_by": "t",
            },
            {
                "event_id": "e2",
                "event_type": "SecurityIssue",
                "payload_json": "{}",
                "source_doc_hash": "h1",
                "created_by": "t",
            },
        ]
    )
    df.to_csv(csv_path, index=False)

    envs = import_events_from_csv(
        store_path, csv_path, Principal(user_id="u1", role=Role.COMPANY_ADMIN)
    )
    assert len(envs) == 2

    # Export snapshot and events
    export_all_to_csv(
        store_path, out_dir, PolicyConfig(), Principal(user_id="u1", role=Role.FINANCE_OPS)
    )
    assert (out_dir / "events.csv").exists()
    assert (out_dir / "snapshot.csv").exists()

    # Snapshot determinism on API
    snap = get_snapshot(
        store_path, PolicyConfig(), Principal(user_id="u1", role=Role.INVESTOR_VIEW)
    )
    assert snap.as_of_events == 2

