#!/usr/bin/env python3
"""
Test script to run the comprehensive sample events JSON and generate Excel workbook.
This tests all 15 event types and the new modular architecture.
"""

import json
import pandas as pd
from pathlib import Path
from capio.api import get_events
from capio.excel_export import build_workbook

def load_events_from_json(file_path: str) -> pd.DataFrame:
    """Load events from JSON file and convert to DataFrame."""
    events = get_events(Path(file_path))
    
    # Extract event data into a flat structure
    events_list = []
    for e in events:
        events_list.append({
            'event_id': e.event.event_id,
            'event_type': getattr(e.event.event_type, "value", e.event.event_type),
            'payload': json.dumps(e.event.payload),  # Store as JSON string
            'meta': json.dumps(e.event.meta.__dict__),  # Store as JSON string
            'event_clock_seq': e.event.meta.event_clock_seq,
            'created_at': e.event.meta.created_at
        })
    
    return pd.DataFrame(events_list)

def main():
    """Main test function."""
    print("🚀 Testing Cap Table Generator with All Event Types")
    print("=" * 60)
    
    # Load sample events
    sample_file = "sample_events.json"
    print(f"📁 Loading events from {sample_file}...")
    
    try:
        events_df = load_events_from_json(sample_file)
        print(f"✅ Loaded {len(events_df)} events")
        
        # Show event type summary
        event_counts = events_df['event_type'].value_counts()
        print("\n📊 Event Type Summary:")
        for event_type, count in event_counts.items():
            print(f"  {event_type}: {count}")
        
        print(f"\n🔧 Generating Excel workbook...")
        
        # Generate workbook with OCF enhancements and formulas
        workbook_bytes = build_workbook(
            events_df=events_df,
            include_formulas=True,
            engine="xlsxwriter",
            ocf_enhanced=True
        )
        
        # Save to file
        output_file = "cap_table_ocf_enhanced_test.xlsx"
        with open(output_file, 'wb') as f:
            f.write(workbook_bytes)
        
        print(f"✅ Excel workbook generated: {output_file}")
        print(f"📊 File size: {len(workbook_bytes):,} bytes")
        
        # Show summary of what was processed
        print(f"\n📋 Processing Summary:")
        print(f"  Total events processed: {len(events_df)}")
        print(f"  Unique event types: {len(event_counts)}")
        print(f"  Date range: {events_df['created_at'].min()} to {events_df['created_at'].max()}")
        
        print(f"\n🎉 Test completed successfully!")
        print(f"   Open {output_file} to view the generated cap table")
        
    except Exception as e:
        print(f"❌ Error during processing: {e}")
        import traceback
        traceback.print_exc()
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())
