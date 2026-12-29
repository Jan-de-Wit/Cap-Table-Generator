from __future__ import annotations

from pathlib import Path

from capio.api import get_events
from capio.excel_export import build_workbook
from capio.validation import ValidationError
import pandas as pd


def demo() -> int:
    """Simple demo of JSON to Excel conversion with comprehensive error handling."""
    json_path = Path("sample_events.json")
    
    if not json_path.exists():
        print(f"Error: {json_path} not found")
        return 1
    
    try:
        # Load events from JSON with validation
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
                "event_clock_seq": e.event.meta.event_clock_seq,
            }
            for e in events
        ])
        
        # Generate Excel workbook
        xlsx_bytes = build_workbook(
            events_df=events_df,
            include_formulas=True,
            engine="xlsxwriter",
            ocf_enhanced=True
        )
        
        # Save to file
        output_path = Path("cap_table_output.xlsx")
        with open(output_path, "wb") as f:
            f.write(xlsx_bytes)
        
        print(f"Excel workbook saved to {output_path}")
        print("Workbook includes:")
        print("- Cap Table with round-by-round ownership")
        print("- Holdings breakdown by stakeholder")
        print("- Convertible instruments tracking")
        print("- Liquidation waterfall simulation")
        print("- Formula-driven calculations for transparency")
        
        return 0
        
    except ValidationError as e:
        print(f"Validation Error: {e}")
        return 1
    except Exception as e:
        print(f"Unexpected error: {e}")
        return 1


if __name__ == "__main__":
    raise SystemExit(demo())