# Cap Table Generator - Architecture Documentation

## Overview

The Cap Table Generator has been completely reworked to support all 15 event types from the JSON Schema with a modular, maintainable architecture. The system now provides comprehensive Excel formula-based calculations and audit trails.

## New Architecture

### Module Structure

```
capio/
├── excel_export.py          # Main orchestrator (simplified)
├── event_extractors/        # Event-specific data extraction
│   ├── __init__.py
│   ├── base.py             # Base extractor class
│   ├── equity.py           # SecurityIssue, RoundClose, PoolIncrease
│   ├── conversions.py      # Conversion, convertible notes, SAFEs
│   ├── exercises.py        # Exercise, warrant exercises
│   ├── transfers.py        # Transfer, Repurchase, Redemption
│   ├── corporate_actions.py # Split, Rebase, Merge
│   ├── special_events.py   # TenderOffer, ChangeOfControl, TGE, Forfeiture
├── sheet_builders/          # Sheet-specific construction
│   ├── __init__.py
│   ├── base.py             # Base sheet builder with common utilities
│   ├── cap_table.py        # Cap Table sheet (existing, refactored)
│   ├── transactions.py     # Transactions log sheet
│   ├── holdings.py         # Holdings breakdown sheet
│   ├── convertibles.py     # Convertibles & derivatives sheet
│   ├── waterfall.py        # Liquidation waterfall sheet
│   ├── parameters.py       # Parameters & config sheet
│   ├── audit.py            # Audit & verification sheet
│   ├── metadata.py         # Metadata & README sheet
├── formula_helpers/         # Excel formula generation utilities
│   ├── __init__.py
│   ├── lookups.py          # XLOOKUP, SUMIFS, etc.
│   ├── calculations.py     # Share calcs, conversions, anti-dilution
│   ├── validators.py       # Parity checks, validation formulas
│   ├── formatters.py       # Number formats, conditional formatting
```

### Sheet Architecture

**New Sheet Layout (7 sheets):**

1. **Metadata** - Generation info, event summary, instructions
2. **Parameters** - Round parameters, policies, configuration
3. **Transactions** - Complete chronological event log with all 15 event types
4. **Holdings** - Current holdings by stakeholder with full detail
5. **Convertibles** - Notes, SAFEs, warrants, options tracking
6. **Cap Table** - Round-by-round ownership view (existing design)
7. **Waterfall** - Liquidation preference waterfall simulation
8. **Audit** - Formula-driven verification and parity checks

**Removed sheets:** Events (replaced by Transactions), Snapshot (redundant), Data_Map (split into typed sheets)

## Event Type Support

### Supported Event Types (15 total)

1. **RoundClose** - Round parameters and context
2. **SecurityIssue** - Equity, options, warrants, convertibles issuance
3. **Exercise** - Option/warrant exercises
4. **Conversion** - Convertible instrument conversions
5. **Transfer** - Secondary transfers between holders
6. **Repurchase** - Company share buybacks
7. **PoolIncrease** - ESOP pool increases
8. **Split** - Stock splits and reverse splits
9. **Redemption** - Share redemptions
10. **TenderOffer** - Company tender offers
11. **ChangeOfControl** - Acquisitions, mergers, liquidations
12. **TokenGenerationEvent** - Web3 token generation
13. **Forfeiture** - Share forfeitures
14. **Rebase** - Cap table rebasing
15. **Merge** - Security class merging

### Security Class Support (30+ types)

**Common Stock Variants:**
- COMMON, COMMON_CLASS_B, COMMON_NON_VOTING, COMMON_TRACKING

**Preferred Stock Variants:**
- PREFERRED, PARTICIPATING_PREF, CAPPED_PARTICIPATING_PREF, REDEEMABLE_PREF, CONVERTIBLE_PREF, NON_PARTICIPATING_PREF

**Convertible Instruments:**
- SAFE_PRE, SAFE_POST, NOTE, CONVERTIBLE_EQUITY, SAFT

**Options and Awards:**
- OPTION_ISO, OPTION_NSO, RSA, RSU, PSU, SAR, PHANTOM

**Warrants and Debt:**
- WARRANT, TOKEN_WARRANT, DEBT_SENIOR, DEBT_SUBORDINATED, DEBT_MEZZANINE

**Specialized Instruments:**
- PIU, TRACKING_SHARE, REVENUE_SHARE, ESOP

## Key Design Principles

1. **Single Responsibility**: Each extractor handles one event category, each builder handles one sheet
2. **DRY**: Common formula patterns in formula_helpers, shared sheet logic in base classes
3. **Type Safety**: Full type hints, validate payload structures
4. **Testability**: Pure functions where possible, dependency injection for testability
5. **Excel Best Practices**: Tables, named ranges, structured references, formula audit trail
6. **Deterministic**: Same input JSON always produces identical Excel output
7. **Performance**: Efficient pandas operations, minimize row-by-row iteration

## Formula Architecture

### Formula Helpers

- **Lookups**: XLOOKUP with INDEX/MATCH fallback, SUMIFS, table references
- **Calculations**: Share calculations, conversions, anti-dilution, vesting, pro-rata
- **Validators**: Parity checks, sum validation, consistency checks
- **Formatters**: Number formats, conditional formatting, freeze panes

### Excel Best Practices

- Structured table references (`tbl_Name[Column]`)
- Named ranges for key parameters
- Formula audit trail with parity checks
- Conditional formatting for status indicators
- Freeze panes and auto-fit columns

## Usage

```python
from capio.excel_export import build_workbook
import pandas as pd

# Load events DataFrame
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

## Migration Notes

- Old `excel_export.py` functions have been removed
- New architecture is backward compatible with existing JSON files
- All existing functionality is preserved with enhanced capabilities
- Formula toggle controls whether Excel formulas are included
- Engine selection supports xlsxwriter (preferred) and openpyxl