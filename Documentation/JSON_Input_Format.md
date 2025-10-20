# JSON Input Format Documentation

This document describes the JSON input format for the Formula-Based Cap Table Generator. The system processes an array of events to build comprehensive cap tables with Excel formulas that calculate share allocations dynamically.

> **📋 Technical Reference**: For complete technical specifications, field definitions, and validation rules, see the [JSON Schema Technical Specification](../docs/JSON_SCHEMA.md).

> **💡 Examples**: For detailed examples of each instrument type and scenario, see the [JSON Examples Guide](../docs/JSON_EXAMPLES.md).

## Overview

The input is a JSON array where each element represents an event in the company's cap table history. Events are processed chronologically to build the final cap table state. **All share calculations are performed by Excel formulas** based on investment amounts, valuations, and round parameters.

### What's New in This Version

This comprehensive format now supports:
- **15+ Event Types**: From basic rounds to complex corporate actions
- **25+ Security Classes**: Including all preferred variants, convertibles, and specialized instruments
- **Advanced Features**: Anti-dilution protection, liquidation preferences, participation rights, pay-to-play provisions
- **Complete Scenarios**: From founder setup to acquisition events

## Event Structure

Each event follows this structure:

```json
{
  "event": {
    "event_id": "unique_event_identifier",
    "event_type": "EventTypeName",
    "payload": {
      // Event-specific data
    },
    "meta": {
      "source_doc_hash": "document_reference",
      "created_by": "user_or_system",
      "created_at": "ISO_timestamp",
      "event_clock_iso": "ISO_timestamp",
      "event_clock_seq": 0
    },
    "version": 1
  },
  "hash": "event_hash_for_verification",
  "tags": {}
}
```

## Key Principles

- **Formula-Driven Calculations**: Share allocations are calculated by Excel formulas using investment amounts and round parameters
- **Investment Amounts**: Provide `investment_amount` and `price_per_share` instead of hardcoded `shares_issued`
- **Dynamic Pricing**: Excel formulas calculate shares as `investment_amount / price_per_share`
- **Comprehensive Instrument Support**: Supports all instrument types from the Knowledge Base

## Quick Start Guide

### Basic Event Types

The system supports these main event types:

1. **RoundClose** - Establishes funding round parameters
2. **SecurityIssue** - Issues equity, options, warrants, or other instruments
3. **Exercise** - Exercise of options or warrants
4. **Conversion** - Conversion of convertible securities
5. **Transfer** - Transfer of securities between parties
6. **PoolIncrease** - Increase in employee stock option pool
7. **Split** - Stock split or reverse split
8. **ChangeOfControl** - Acquisition, merger, or liquidation events

### Security Classes Overview

The system supports these security classes:

**Common Stock:**
- `COMMON` - Standard common stock
- `COMMON_CLASS_B` - Super-voting common stock
- `COMMON_NON_VOTING` - Non-voting common stock

**Preferred Stock:**
- `PREFERRED` - Standard preferred stock
- `PARTICIPATING_PREF` - Participating preferred stock
- `CAPPED_PARTICIPATING_PREF` - Capped participating preferred
- `REDEEMABLE_PREF` - Redeemable preferred stock

**Convertible Instruments:**
- `SAFE_PRE` - Pre-money SAFE
- `SAFE_POST` - Post-money SAFE
- `NOTE` - Convertible promissory note
- `CONVERTIBLE_EQUITY` - Convertible equity instrument

**Options and Awards:**
- `OPTION_ISO` - Incentive Stock Option
- `OPTION_NSO` - Non-Qualified Stock Option
- `RSA` - Restricted Stock Award
- `RSU` - Restricted Stock Unit
- `SAR` - Stock Appreciation Rights

**Other Instruments:**
- `WARRANT` - Warrant
- `DEBT_SENIOR` - Senior secured debt
- `PIU` - Profits Interest Units (LLC)

> **📖 Complete List**: See the [Technical Schema](../docs/JSON_SCHEMA.md) for the full enumeration of all 25+ security classes.

## Event Types

### 1. RoundClose

Closes a funding round and establishes round parameters.

```json
{
  "event_type": "RoundClose",
  "payload": {
    "round_name": "Seed Round",
    "round_date": "2023-01-15",
    "pre_money_valuation": 5000000,
    "new_money": 2000000,
    "post_money_valuation": 7000000,
    "price_per_share": 0.227,
    "currency": "USD",
    "params": [
      {"key": "pre_money_valuation", "value": 5000000},
      {"key": "new_money", "value": 2000000},
      {"key": "post_money_valuation", "value": 7000000},
      {"key": "price_per_share", "value": 0.227},
      {"key": "esop_target_pct_post", "value": 0.15},
      {"key": "anti_dilution_type", "value": "broad_based_weighted_average"},
      {"key": "pro_rata_enabled", "value": true}
    ]
  }
}
```

**Required Fields:**
- `round_name`: Name of the round (e.g., "Seed Round", "Series A")
- `round_date`: Date in YYYY-MM-DD format
- `pre_money_valuation`: Company valuation before the round
- `new_money`: Amount raised in this round
- `post_money_valuation`: Company valuation after the round
- `price_per_share`: Price per share for this round
- `currency`: Currency code (e.g., "USD", "EUR")

**Optional Fields:**
- `params`: Array of key-value pairs for round-specific parameters
  - `esop_target_pct_pre`: Target ESOP percentage pre-money
  - `esop_target_pct_post`: Target ESOP percentage post-money
  - `anti_dilution_type`: "broad_based_weighted_average" or "full_ratchet"
  - `pro_rata_enabled`: Boolean for pro-rata rights
  - `convertibles_convert`: Boolean for convertible conversion triggers
  - `warrants_exercise`: Boolean for warrant exercise triggers

### 2. SecurityIssue

Issues equity securities, options, or other instruments. **Shares are calculated by Excel formulas**.

```json
{
  "event_type": "SecurityIssue",
  "payload": {
    "holder_id": "seed_investor_1",
    "holder_name": "Acme Ventures",
    "group": "Investors",
    "security_class": "PREFERRED",
    "security_series": "SEED",
    "investment_amount": 2000000,
    "price_per_share": 0.227,
    "liquidation_preference": {
      "multiple": 1.0,
      "participating": false
    },
    "anti_dilution": {
      "type": "broad_based_weighted_average",
      "denominator_includes_pool": true
    },
    "conversion_rights": {
      "automatic_conversion_triggers": ["qualified_ipo", "majority_vote"],
      "conversion_ratio": 1.0
    }
  }
}
```

**Security Classes:**
- `COMMON`: Common stock
- `PREFERRED`: Preferred stock (Series Seed/A/B/C/etc.)
- `OPTION_ISO`: Incentive Stock Option
- `OPTION_NSO`: Non-Qualified Stock Option
- `RSA`: Restricted Stock Award
- `RSU`: Restricted Stock Unit
- `SAR`: Stock Appreciation Rights
- `NOTE`: Convertible Note
- `SAFE_PRE`: Pre-money SAFE
- `SAFE_POST`: Post-money SAFE
- `WARRANT`: Warrant
- `ESOP`: Employee Stock Option Pool

**Required Fields:**
- `holder_id` or `holder_name`: Unique identifier for the holder
- `group`: Stakeholder group ("Founders & ESOP", "Direct shareholders", "Investors")
- `security_class`: Type of security being issued

**Share Calculation Fields:**
- `investment_amount`: Amount invested (for Excel formula calculation)
- `price_per_share`: Issue price per share
- `shares_issued`: Optional - if provided, used directly; otherwise calculated from investment

**Optional Fields:**
- `strike_price`: Exercise price for options/warrants
- `vesting_schedule`: Vesting terms for equity awards
- `liquidation_preference`: Preference terms for preferred stock
- `anti_dilution`: Anti-dilution protection terms
- `conversion_rights`: Conversion terms and triggers
- `pro_rata_rights`: Boolean for pro-rata participation rights

### 3. PoolIncrease

Increases the employee stock option pool.

```json
{
  "event_type": "PoolIncrease",
  "payload": {
    "pool_name": "ESOP",
    "holder_name": "Employee Stock Option Pool",
    "group": "Founders & ESOP",
    "shares_added": 2000000,
    "total_pool_size": 2000000,
    "pool_percentage": 9.09,
    "allocation_method": "pre_money"
  }
}
```

**Required Fields:**
- `shares_added`: Number of shares added to the pool
- `allocation_method`: "pre_money" or "post_money"

**Optional Fields:**
- `pool_name`: Name of the pool
- `holder_name`: Display name for the pool
- `pool_percentage`: Target percentage of fully diluted shares

### 4. Convertible Note (SecurityIssue with security_class: "NOTE")

```json
{
  "event_type": "SecurityIssue",
  "payload": {
    "holder_id": "bridge_note_1",
    "holder_name": "Gamma Lending",
    "group": "Investors",
    "security_class": "NOTE",
    "principal_amount": 300000,
    "interest_rate": 8.0,
    "maturity_date": "2024-03-01",
    "valuation_cap": 10000000,
    "discount_percentage": 15,
    "conversion_triggers": ["qualified_financing", "maturity", "liquidation_event"]
  }
}
```

**Required Fields:**
- `principal_amount`: Principal amount of the note
- `interest_rate`: Annual interest rate (percentage)
- `maturity_date`: Maturity date in YYYY-MM-DD format
- `conversion_triggers`: Array of events that trigger conversion

**Optional Fields:**
- `valuation_cap`: Valuation cap for conversion
- `discount_percentage`: Discount percentage for conversion

### 5. SAFE (SecurityIssue with security_class: "SAFE_PRE" or "SAFE_POST")

```json
{
  "event_type": "SecurityIssue",
  "payload": {
    "holder_id": "safe_investor_1",
    "holder_name": "Beta Capital",
    "group": "Investors",
    "security_class": "SAFE_POST",
    "investment_amount": 500000,
    "valuation_cap": 8000000,
    "discount_percentage": 20,
    "conversion_triggers": ["qualified_financing", "liquidation_event", "ipo"],
    "most_favored_nation": true,
    "is_post_money": true
  }
}
```

**Required Fields:**
- `investment_amount`: Amount invested
- `conversion_triggers`: Array of events that trigger conversion

**Optional Fields:**
- `valuation_cap`: Valuation cap for conversion
- `discount_percentage`: Discount percentage for conversion
- `most_favored_nation`: Boolean for MFN clause
- `is_post_money`: Boolean indicating post-money SAFE

### 6. Warrant (SecurityIssue with security_class: "WARRANT")

```json
{
  "event_type": "SecurityIssue",
  "payload": {
    "holder_id": "warrant_holder_1",
    "holder_name": "Strategic Partner",
    "group": "Investors",
    "security_class": "WARRANT",
    "warrant_shares": 200000,
    "exercise_price": 0.50,
    "expiration_date": "2030-01-01",
    "exercise_triggers": ["qualified_financing", "liquidation_event"],
    "coverage_percentage": 10
  }
}
```

**Required Fields:**
- `warrant_shares`: Number of warrant shares
- `exercise_price`: Exercise price per share
- `expiration_date`: Expiration date in YYYY-MM-DD format

**Optional Fields:**
- `exercise_triggers`: Array of events that trigger exercise
- `coverage_percentage`: Percentage of debt covered by warrants

### 7. Restricted Stock Award (SecurityIssue with security_class: "RSA")

```json
{
  "event_type": "SecurityIssue",
  "payload": {
    "holder_id": "rsa_holder_1",
    "holder_name": "Early Employee",
    "group": "Direct shareholders",
    "security_class": "RSA",
    "shares_issued": 75000,
    "price_per_share": 0.001,
    "total_value": 75,
    "vesting_schedule": {
      "type": "time_based",
      "cliff_months": 12,
      "vesting_months": 48,
      "vested_shares": 0
    },
    "repurchase_rights": true
  }
}
```

### 8. RSU (SecurityIssue with security_class: "RSU")

```json
{
  "event_type": "SecurityIssue",
  "payload": {
    "holder_id": "employee_2",
    "holder_name": "John Doe",
    "group": "Direct shareholders",
    "security_class": "RSU",
    "shares_issued": 50000,
    "price_per_share": 0.00,
    "total_value": 0,
    "vesting_schedule": {
      "type": "time_based",
      "cliff_months": 12,
      "vesting_months": 48,
      "vested_shares": 0
    },
    "settlement_method": "net_share_settlement"
  }
}
```

### 9. Stock Appreciation Rights (SecurityIssue with security_class: "SAR")

```json
{
  "event_type": "SecurityIssue",
  "payload": {
    "holder_id": "sar_holder_1",
    "holder_name": "Executive",
    "group": "Direct shareholders",
    "security_class": "SAR",
    "shares_issued": 100000,
    "base_price": 1.00,
    "total_value": 0,
    "vesting_schedule": {
      "type": "time_based",
      "cliff_months": 12,
      "vesting_months": 48,
      "vested_shares": 0
    },
    "settlement_method": "cash_settlement"
  }
}
```

## Excel Formula Calculations

The system generates Excel formulas that calculate shares dynamically:

### Investment-Based Share Calculation

For equity instruments with `investment_amount`:

```excel
=IF(NewShares > 0, NewShares, InvestmentAmount / PricePerShare)
```

### Round-Based Calculations

Shares are calculated per round using:
- Round parameters from `RoundClose` events
- Investment amounts from `SecurityIssue` events
- Price per share from round or instrument-specific pricing

### Conversion Logic

Convertible instruments (Notes, SAFEs) convert based on:
- Valuation caps vs. discount pricing
- Round trigger conditions
- Post-money vs. pre-money SAFE semantics

## Common Cap Table Scenarios

### Scenario 1: Founder-Only Company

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
      "meta": {"event_clock_seq": 0},
      "version": 1
    }
  }
]
```

### Scenario 2: Seed Round with Investment

```json
[
  {
    "event": {
      "event_id": "evt_001",
      "event_type": "RoundClose",
      "payload": {
        "round_name": "Seed Round",
        "round_date": "2023-01-15",
        "pre_money_valuation": 5000000,
        "new_money": 2000000,
        "post_money_valuation": 7000000,
        "price_per_share": 0.227
      },
      "meta": {"event_clock_seq": 0},
      "version": 1
    }
  },
  {
    "event": {
      "event_id": "evt_002",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_name": "Acme Ventures",
        "group": "Investors",
        "security_class": "PREFERRED",
        "security_series": "SEED",
        "investment_amount": 2000000,
        "price_per_share": 0.227
      },
      "meta": {"event_clock_seq": 1},
      "version": 1
    }
  }
]
```

### Scenario 3: Series A with SAFE/Note Conversions

```json
[
  // ... previous events ...
  {
    "event": {
      "event_id": "evt_008",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_name": "Beta Capital",
        "group": "Investors",
        "security_class": "SAFE_POST",
        "investment_amount": 500000,
        "valuation_cap": 8000000,
        "discount_percentage": 20,
        "conversion_triggers": ["qualified_financing"],
        "is_post_money": true
      },
      "meta": {"event_clock_seq": 7},
      "version": 1
    }
  },
  {
    "event": {
      "event_id": "evt_009",
      "event_type": "RoundClose",
      "payload": {
        "round_name": "Series A",
        "round_date": "2023-06-01",
        "pre_money_valuation": 15000000,
        "new_money": 5000000,
        "post_money_valuation": 20000000,
        "price_per_share": 1.00,
        "params": [
          {"key": "convertibles_convert", "value": true}
        ]
      },
      "meta": {"event_clock_seq": 8},
      "version": 1
    }
  }
]
```

> **📚 More Scenarios**: For comprehensive scenario examples including secondary transactions, change of control events, and complex multi-round structures, see the [JSON Examples Guide](../docs/JSON_EXAMPLES.md).

## Advanced Features

### Anti-Dilution Protection

The system supports three types of anti-dilution protection:

1. **Broad-Based Weighted Average** (most common)
2. **Narrow-Based Weighted Average**
3. **Full-Ratchet** (most protective to investors)

```json
{
  "anti_dilution": {
    "type": "broad_based_weighted_average",
    "denominator_includes_pool": true,
    "adjustment_threshold": 0.1
  }
}
```

### Liquidation Preferences

Preferred stock can have various liquidation preference structures:

```json
{
  "liquidation_preference": {
    "multiple": 1.5,
    "participating": true,
    "cap": 3.0,
    "seniority": "senior"
  }
}
```

### Participation Rights

Investors can have different participation rights:

- **Pro Rata Rights**: Right to maintain ownership percentage
- **Super Pro Rata**: Right to purchase more than pro rata
- **Fixed Percentage Maintenance**: Contractual top-up rights

```json
{
  "pro_rata_rights": {
    "enabled": true,
    "super_pro_rata": true,
    "super_pro_rata_multiple": 2.0,
    "fixed_percentage_maintenance": false
  }
}
```

> **🔧 Technical Details**: For complete mathematical specifications and formulas, see the [Technical Schema](../docs/JSON_SCHEMA.md).

## Processing Rules

1. **Chronological Order**: Events are processed in `event_clock_seq` order
2. **Round Context**: `SecurityIssue` events after a `RoundClose` are assigned to that round
3. **Share Calculation**: Excel formulas calculate shares from investment amounts and round pricing
4. **ESOP Allocation**: Pool increases can be pre-money or post-money based on `allocation_method`
5. **Conversion Logic**: Convertibles convert based on `conversion_triggers` and round parameters
6. **Formula Generation**: All calculations are performed by Excel formulas referencing normalized data tables

## Validation

The system validates:
- Required fields are present
- Event types are recognized
- Chronological ordering is maintained
- Round parameters are consistent
- Security classes are valid
- Investment amounts and pricing are provided for formula calculations

## Error Handling

- Missing required fields result in default values
- Invalid event types are skipped with warnings
- Malformed JSON is handled gracefully
- Formula errors are caught with IFERROR guards
- Investment amounts without pricing default to 0 shares

## Troubleshooting

### Common Issues

**Q: My shares aren't calculating correctly**
A: Ensure you provide both `investment_amount` and `price_per_share` for the system to calculate shares dynamically.

**Q: Convertibles aren't converting**
A: Check that the `RoundClose` event has `"convertibles_convert": true` in the params array.

**Q: Anti-dilution adjustments seem wrong**
A: Verify the `anti_dilution` type and ensure the denominator includes the option pool if specified in your charter.

**Q: Pro rata rights aren't working**
A: Confirm that `pro_rata_enabled` is set to true in the round parameters and that investors have `pro_rata_rights.enabled: true`.

### Getting Help

- **Technical Issues**: Check the [Technical Schema](../docs/JSON_SCHEMA.md) for detailed field specifications
- **Examples**: See the [JSON Examples Guide](../docs/JSON_EXAMPLES.md) for comprehensive scenarios
- **Validation**: Use the system's built-in validation to identify specific field issues

## Output

The JSON input is processed to generate an Excel workbook with:
- **Parameters Sheet**: Round-specific parameters and lookup helpers
- **Data_Map Sheet**: Normalized tables for all instruments (including InvestmentAmount and PricePerShare columns)
- **Cap Table Sheet**: Formula-driven cap table with dynamic share calculations
- **Audit Sheet**: Verification checks and breakdowns
- **Events Sheet**: Original input data for reference
- **Snapshot Sheet**: Empty compatibility sheet

## Excel Formula Examples

### Dynamic Share Calculation
```excel
=IF(SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Stakeholder], $A3, tbl_Issuances[Round], $B1) > 0, 
   SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Stakeholder], $A3, tbl_Issuances[Round], $B1), 
   IF(SUMIFS(tbl_Issuances[PricePerShare], tbl_Issuances[Stakeholder], $A3, tbl_Issuances[Round], $B1) > 0, 
      SUMIFS(tbl_Issuances[InvestmentAmount], tbl_Issuances[Stakeholder], $A3, tbl_Issuances[Round], $B1) / 
      SUMIFS(tbl_Issuances[PricePerShare], tbl_Issuances[Stakeholder], $A3, tbl_Issuances[Round], $B1), 
      0))
```

This formula:
1. Uses `NewShares` if provided directly
2. Otherwise calculates `InvestmentAmount / PricePerShare`
3. Returns 0 if no pricing information is available
4. Handles multiple issuances per stakeholder per round
