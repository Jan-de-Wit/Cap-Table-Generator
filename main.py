from __future__ import annotations

from pathlib import Path

from capio.api import get_events
from capio.excel_export import build_workbook
import pandas as pd


def demo() -> int:
    """Simple demo of JSON to Excel conversion."""
    json_path = Path("sample_events_all_types.json")
    
    if not json_path.exists():
        print(f"Error: {json_path} not found")
        return 1
    
    # Load events from JSON
    events = get_events(json_path)
    print(f"Loaded {len(events)} events from {json_path}")
    
    # Convert to DataFrame
    events_df = pd.DataFrame([
        {
            "event_id": e.event.event_id,
            "event_type": getattr(e.event.event_type, "value", e.event.event_type),
            "payload": e.event.payload,
            "created_at": e.event.meta.created_at,
            "created_by": e.event.meta.created_by,
        }
        for e in events
    ])
    
    # Generate Excel workbook
    xlsx_bytes = build_workbook(
        events_df=events_df,
        include_formulas=True,
        engine="xlsxwriter"
    )
    
    # Save to file
    output_path = Path("cap_table_output.xlsx")
    with open(output_path, "wb") as f:
        f.write(xlsx_bytes)
    
    print(f"Excel workbook saved to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(demo())