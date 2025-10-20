# Cap Table Generator

A comprehensive Python tool for generating Excel-based cap tables from JSON event data, supporting all major cap table events and instruments with formula-driven calculations and audit trails.

## Features

### Complete Event Support (15 Event Types)
- **Equity Events**: RoundClose, SecurityIssue, PoolIncrease
- **Conversion Events**: Conversion, Exercise
- **Transfer Events**: Transfer, Repurchase, Redemption
- **Corporate Actions**: Split, Rebase, Merge
- **Special Events**: TenderOffer, ChangeOfControl, TokenGenerationEvent, Forfeiture

### Comprehensive Security Types (30+ Types)
- **Common Stock**: COMMON, COMMON_CLASS_B, COMMON_NON_VOTING, COMMON_TRACKING
- **Preferred Stock**: PREFERRED, PARTICIPATING_PREF, CAPPED_PARTICIPATING_PREF, etc.
- **Convertibles**: SAFE_PRE, SAFE_POST, NOTE, CONVERTIBLE_EQUITY, SAFT
- **Options & Awards**: OPTION_ISO, OPTION_NSO, RSA, RSU, PSU, SAR, PHANTOM
- **Warrants & Debt**: WARRANT, TOKEN_WARRANT, DEBT_SENIOR, etc.
- **Specialized**: PIU, TRACKING_SHARE, REVENUE_SHARE, ESOP

### Advanced Excel Features
- **Formula-Driven Calculations**: XLOOKUP, SUMIFS, structured table references
- **Audit Trail**: Complete formula audit with parity checks
- **8 Comprehensive Sheets**: Metadata, Parameters, Transactions, Holdings, Convertibles, Cap Table, Waterfall, Audit
- **Conditional Formatting**: Status indicators and error highlighting
- **Cross-Sheet Validation**: Automated consistency checks

## Installation

```bash
# Clone the repository
git clone <repository-url>
cd cap-table-generator

# Install dependencies
pip install -r requirements.txt

# Or install in development mode
pip install -e .
```

## Quick Start

```python
from capio.excel_export import build_workbook
import pandas as pd

# Load events from JSON
events_df = pd.read_json('sample_events_all_types.json')

# Generate Excel workbook
workbook_bytes = build_workbook(
    events_df=events_df,
    include_formulas=True,
    engine="xlsxwriter"
)

# Save to file
with open('cap_table_output.xlsx', 'wb') as f:
    f.write(workbook_bytes)
```

## JSON Input Format

The tool accepts JSON files with event-driven architecture. Each event represents a discrete change to the cap table:

```json
[
  {
    "event": {
      "event_id": "evt_001",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_name": "Alice Johnson",
        "group": "Founders & ESOP",
        "security_class": "COMMON",
        "shares_issued": 10000000,
        "price_per_share": 0.001
      },
      "meta": {
        "created_at": "2023-01-01T00:00:00+00:00",
        "event_clock_seq": 0
      }
    }
  }
]
```

See `sample_events_all_types.json` for comprehensive examples of all 15 event types.

## Excel Output

The generated workbook contains 8 sheets:

1. **Metadata** - Generation info, event summary, instructions
2. **Parameters** - Round parameters, policies, configuration
3. **Transactions** - Complete chronological event log
4. **Holdings** - Current holdings by stakeholder
5. **Convertibles** - Notes, SAFEs, warrants, options tracking
6. **Cap Table** - Round-by-round ownership view
7. **Waterfall** - Liquidation preference simulation
8. **Audit** - Formula-driven verification and parity checks

## Architecture

The system uses a modular architecture with clear separation of concerns:

- **Event Extractors**: Process specific event types and extract relevant data
- **Sheet Builders**: Construct Excel sheets with formulas and formatting
- **Formula Helpers**: Generate Excel formulas for calculations and validation
- **Base Classes**: Common functionality and utilities

See `docs/ARCHITECTURE.md` for detailed architecture documentation.

## Event Processing

Each event type is processed by specialized extractors that understand the specific data requirements and business logic. See `docs/EVENT_PROCESSING.md` for detailed processing information.

## Sheet Specifications

Detailed specifications for each Excel sheet, including table structures, formulas, and formatting standards, are available in `docs/SHEET_SPECIFICATIONS.md`.

## Examples

### Basic Usage

```python
import pandas as pd
from capio.excel_export import build_workbook

# Load sample data
events_df = pd.read_json('sample_events.json')

# Generate workbook
workbook_bytes = build_workbook(events_df=events_df)

# Save to file
with open('output.xlsx', 'wb') as f:
    f.write(workbook_bytes)
```

### With Custom Settings

```python
workbook_bytes = build_workbook(
    events_df=events_df,
    include_formulas=True,  # Enable Excel formulas
    engine="xlsxwriter"     # Use xlsxwriter engine
)
```

### Streamlit Integration

```python
import streamlit as st
from capio.excel_export import build_workbook

# File upload
uploaded_file = st.file_uploader("Upload JSON events file", type="json")

if uploaded_file:
    events_df = pd.read_json(uploaded_file)
    
    # Generate workbook
    workbook_bytes = build_workbook(events_df=events_df)
    
    # Download button
    st.download_button(
        label="Download Cap Table",
        data=workbook_bytes,
        file_name="cap_table.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
```

## Testing

```bash
# Run tests
python -m pytest tests/

# Run with coverage
python -m pytest tests/ --cov=capio
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For questions, issues, or contributions, please:
- Open an issue on GitHub
- Check the documentation in the `docs/` folder
- Review the sample files for usage examples