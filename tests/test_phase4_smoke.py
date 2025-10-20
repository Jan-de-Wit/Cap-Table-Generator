from __future__ import annotations

from pathlib import Path

import pandas as pd

from capio.excel_export import build_workbook


def test_excel_builds_with_formulas(tmp_path: Path) -> None:
    events_df = pd.DataFrame([
        {"event_id": "e1", "event_type": "RoundClose", "created_at": "", "created_by": ""},
        {"event_id": "e2", "event_type": "SecurityIssue", "created_at": "", "created_by": ""},
    ])
    snap_df = pd.DataFrame([
        {"version": 1, "as_of_events": 2, "repro_hash": "h"},
    ])
    data = build_workbook(
        events_df=events_df,
        snapshot_df=snap_df,
        include_formulas=True,
        engine="xlsxwriter",
    )
    assert isinstance(data, (bytes, bytearray))
    assert len(data) > 0

