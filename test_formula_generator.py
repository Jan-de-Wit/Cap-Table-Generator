#!/usr/bin/env python3
"""
Test script for Formula-Based Cap Table Generator
Generates Excel workbook from sample_events.json and saves it for verification
"""

import json
import pandas as pd
from pathlib import Path
from capio.excel_export import build_workbook


def load_events_from_json(json_path: Path) -> pd.DataFrame:
    """Load events from JSON file and convert to DataFrame."""
    with open(json_path, 'r') as f:
        events = json.load(f)
    
    # Convert to DataFrame format expected by the system
    rows = []
    for event in events:
        event_data = event.get("event", {})
        rows.append({
            "event_id": event_data.get("event_id", ""),
            "event_type": event_data.get("event_type", ""),
            "payload": json.dumps(event_data.get("payload", {})),
            "meta": json.dumps(event_data.get("meta", {})),
            "version": event_data.get("version", 1),
            "hash": event.get("hash", ""),
            "tags": json.dumps(event.get("tags", {}))
        })
    
    return pd.DataFrame(rows)


def main():
    """Generate cap table workbook from sample events."""
    # Load sample events
    sample_path = Path("sample_events.json")
    if not sample_path.exists():
        print(f"Error: {sample_path} not found")
        return 1
    
    print(f"Loading events from {sample_path}")
    events_df = load_events_from_json(sample_path)
    print(f"Loaded {len(events_df)} events")
    
    # Generate workbook
    print("Generating Excel workbook...")
    try:
        workbook_bytes = build_workbook(
            events_df=events_df,
            include_formulas=True,
            engine="xlsxwriter"
        )
        
        # Save workbook
        output_path = Path("cap_table_formula_based.xlsx")
        with open(output_path, 'wb') as f:
            f.write(workbook_bytes)
        
        print(f"✅ Workbook generated successfully: {output_path}")
        print(f"File size: {len(workbook_bytes):,} bytes")
        
        # Basic validation
        print("\n📊 Workbook Contents:")
        print("- Parameters Sheet: Round-specific parameters and lookup helpers")
        print("- Data_Map Sheet: Normalized tables (Stakeholders, Issuances, Notes, SAFEs, Warrants, Conversions)")
        print("- Cap Table Sheet: Formula-driven cap table with spacer columns")
        print("- Audit Sheet: Verification checks and breakdowns")
        print("- Events Sheet: Original input data")
        print("- Snapshot Sheet: Empty compatibility sheet")
        
        print("\n🔍 Next Steps:")
        print("1. Open the workbook in Excel")
        print("2. Verify formulas calculate correctly")
        print("3. Check Audit sheet for 'OK' status")
        print("4. Verify spacer columns are blank")
        print("5. Test parameter changes in Parameters sheet")
        
        return 0
        
    except Exception as e:
        print(f"❌ Error generating workbook: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
