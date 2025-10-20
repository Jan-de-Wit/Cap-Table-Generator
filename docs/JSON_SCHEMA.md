# JSON Schema Technical Specification

This document provides the complete technical specification for the JSON input format used by the Cap Table Generator. It encompasses all instrument types, event types, and features from the Knowledge Base, enabling comprehensive cap table modeling with Excel formula-based calculations.

## Table of Contents

1. [Schema Overview](#schema-overview)
2. [Event Type Taxonomy](#event-type-taxonomy)
3. [Security Class Enumeration](#security-class-enumeration)
4. [Field Specifications](#field-specifications)
5. [Advanced Features](#advanced-features)
6. [Validation Rules](#validation-rules)
7. [Mathematical Specifications](#mathematical-specifications)

## Schema Overview

The JSON input follows an event-driven architecture where each event represents a discrete change to the cap table. All events are processed chronologically to build the final cap table state.

### Base Event Structure

```json
{
  "event": {
    "event_id": "string",
    "event_type": "EventTypeName",
    "payload": {
      // Event-specific data
    },
    "meta": {
      "source_doc_hash": "string",
      "created_by": "string",
      "created_at": "ISO_timestamp",
      "event_clock_iso": "ISO_timestamp",
      "event_clock_seq": "integer"
    },
    "version": 1
  },
  "hash": "string",
  "tags": {}
}
```

## Event Type Taxonomy

### 1. RoundClose

Establishes round parameters and context for subsequent security issuances.

**Required Fields:**
- `round_name`: String identifier for the round
- `round_date`: Date in YYYY-MM-DD format
- `pre_money_valuation`: Decimal - company valuation before round
- `new_money`: Decimal - amount raised in this round
- `post_money_valuation`: Decimal - company valuation after round
- `price_per_share`: Decimal - price per share for this round
- `currency`: String - currency code (e.g., "USD", "EUR")

**Optional Fields:**
- `params`: Array of key-value pairs for round-specific parameters
  - `esop_target_pct_pre`: Target ESOP percentage pre-money
  - `esop_target_pct_post`: Target ESOP percentage post-money
  - `anti_dilution_type`: "broad_based_weighted_average", "narrow_based_weighted_average", or "full_ratchet"
  - `pro_rata_enabled`: Boolean for pro-rata rights
  - `convertibles_convert`: Boolean for convertible conversion triggers
  - `warrants_exercise`: Boolean for warrant exercise triggers
  - `pay_to_play_enabled`: Boolean for pay-to-play provisions
  - `redemption_rights`: Boolean for redemption rights

### 2. SecurityIssue

Issues equity securities, options, warrants, or other instruments.

**Required Fields:**
- `holder_id` or `holder_name`: Unique identifier for the holder
- `group`: Stakeholder group ("Founders & ESOP", "Direct shareholders", "Investors")
- `security_class`: Type of security being issued

**Share Calculation Fields:**
- `investment_amount`: Amount invested (for Excel formula calculation)
- `price_per_share`: Issue price per share
- `shares_issued`: Optional - if provided, used directly; otherwise calculated from investment

### 3. Exercise

Exercise of stock options or warrants.

**Required Fields:**
- `holder_id` or `holder_name`: Identifier of the exercising party
- `security_class`: Class of security being exercised
- `shares_exercised`: Number of shares exercised
- `exercise_price`: Price per share paid for exercise

**Optional Fields:**
- `exercise_date`: Date of exercise (defaults to event date)
- `net_exercise`: Boolean indicating net exercise (shares withheld for taxes)
- `tax_withholding_shares`: Number of shares withheld for taxes

### 4. Conversion

Conversion of convertible securities into equity.

**Required Fields:**
- `holder_id` or `holder_name`: Identifier of the converting party
- `security_class_from`: Original security class
- `security_class_to`: Target security class after conversion
- `conversion_price`: Effective conversion price per share

**Optional Fields:**
- `conversion_ratio`: Conversion ratio (defaults to 1.0)
- `accrued_interest`: Accrued interest for convertible notes
- `conversion_triggers`: Array of triggers that caused conversion

### 5. Transfer

Transfer of securities between parties.

**Required Fields:**
- `from_holder`: Identifier of the transferring party
- `to_holder`: Identifier of the receiving party
- `security_class`: Class of security being transferred
- `shares_transferred`: Number of shares transferred

**Optional Fields:**
- `transfer_price`: Price per share for the transfer
- `transfer_type`: "secondary", "gift", "inheritance", "divorce", etc.
- `restrictions`: Any transfer restrictions

### 6. Repurchase

Company repurchase of its own shares.

**Required Fields:**
- `holder_id` or `holder_name`: Identifier of the selling party
- `security_class`: Class of security being repurchased
- `shares_repurchased`: Number of shares repurchased
- `repurchase_price`: Price per share paid

**Optional Fields:**
- `repurchase_reason`: Reason for repurchase
- `vesting_acceleration`: Boolean for vesting acceleration

### 7. PoolIncrease

Increase in employee stock option pool.

**Required Fields:**
- `shares_added`: Number of shares added to the pool
- `allocation_method`: "pre_money" or "post_money"

**Optional Fields:**
- `pool_name`: Name of the pool
- `holder_name`: Display name for the pool
- `pool_percentage`: Target percentage of fully diluted shares

### 8. Split

Stock split or reverse split event.

**Required Fields:**
- `split_ratio`: Split ratio (e.g., 2.0 for 2:1 split, 0.5 for 1:2 reverse split)
- `security_class`: Class of security affected

**Optional Fields:**
- `split_date`: Effective date of split
- `adjustment_factor`: Calculated adjustment factor for prices/strikes

### 9. Redemption

Redemption of securities by the company.

**Required Fields:**
- `holder_id` or `holder_name`: Identifier of the redeeming party
- `security_class`: Class of security being redeemed
- `shares_redeemed`: Number of shares redeemed
- `redemption_price`: Price per share paid

**Optional Fields:**
- `redemption_date`: Date of redemption
- `redemption_reason`: Reason for redemption

### 10. TenderOffer

Company-led tender offer to purchase shares.

**Required Fields:**
- `offer_price`: Price offered per share
- `security_class`: Class of security targeted
- `max_shares`: Maximum shares the company will purchase

**Optional Fields:**
- `offer_period_start`: Start date of offer period
- `offer_period_end`: End date of offer period
- `proration_factor`: Proration factor if oversubscribed

### 11. ChangeOfControl

Change of control event (acquisition, merger, etc.).

**Required Fields:**
- `transaction_type`: "acquisition", "merger", "liquidation", etc.
- `transaction_value`: Total transaction value
- `per_share_value`: Value per share

**Optional Fields:**
- `acquirer_name`: Name of acquiring entity
- `transaction_date`: Date of transaction
- `acceleration_triggers`: Array of acceleration triggers

### 12. TokenGenerationEvent

Token generation event for Web3 companies.

**Required Fields:**
- `token_name`: Name of the token
- `total_supply`: Total token supply
- `token_price`: Price per token

**Optional Fields:**
- `token_symbol`: Token symbol
- `vesting_schedule`: Token vesting schedule
- `utility_rights`: Array of utility rights

### 13. Forfeiture

Forfeiture of unvested securities.

**Required Fields:**
- `holder_id` or `holder_name`: Identifier of the forfeiting party
- `security_class`: Class of security being forfeited
- `shares_forfeited`: Number of shares forfeited

**Optional Fields:**
- `forfeiture_reason`: Reason for forfeiture
- `return_to_pool`: Boolean indicating if shares return to option pool

### 14. Rebase

Rebase event for adjusting cap table structure.

**Required Fields:**
- `rebase_factor`: Factor by which to adjust share counts
- `affected_security_classes`: Array of security classes affected

**Optional Fields:**
- `rebase_reason`: Reason for rebase
- `price_adjustment`: Price adjustment factor

### 15. Merge

Merge of security classes or series.

**Required Fields:**
- `from_security_class`: Original security class
- `to_security_class`: Target security class
- `merge_ratio`: Ratio for merging shares

**Optional Fields:**
- `merge_date`: Effective date of merge
- `merge_reason`: Reason for merge

## Security Class Enumeration

### Common Stock Variants

- `COMMON`: Standard common stock
- `COMMON_CLASS_B`: Super-voting common stock (multiple votes per share)
- `COMMON_NON_VOTING`: Non-voting common stock
- `COMMON_TRACKING`: Tracking stock for specific business lines

### Preferred Stock Variants

- `PREFERRED`: Standard preferred stock
- `PARTICIPATING_PREF`: Participating preferred stock
- `CAPPED_PARTICIPATING_PREF`: Capped participating preferred stock
- `REDEEMABLE_PREF`: Redeemable preferred stock
- `CONVERTIBLE_PREF`: Convertible preferred stock
- `NON_PARTICIPATING_PREF`: Non-participating preferred stock

### Convertible Instruments

- `SAFE_PRE`: Pre-money SAFE
- `SAFE_POST`: Post-money SAFE
- `NOTE`: Convertible promissory note
- `CONVERTIBLE_EQUITY`: Convertible equity instrument
- `SAFT`: Simple Agreement for Future Tokens

### Options and Awards

- `OPTION_ISO`: Incentive Stock Option
- `OPTION_NSO`: Non-Qualified Stock Option
- `RSA`: Restricted Stock Award
- `RSU`: Restricted Stock Unit
- `PSU`: Performance Stock Unit
- `SAR`: Stock Appreciation Rights
- `PHANTOM`: Phantom stock/units

### Warrants and Debt

- `WARRANT`: Standard warrant
- `TOKEN_WARRANT`: Token warrant
- `DEBT_SENIOR`: Senior secured debt
- `DEBT_SUBORDINATED`: Subordinated debt
- `DEBT_MEZZANINE`: Mezzanine debt

### Specialized Instruments

- `PIU`: Profits Interest Units (LLC)
- `TRACKING_SHARE`: Tracking stock
- `REVENUE_SHARE`: Revenue-based financing instrument
- `ESOP`: Employee Stock Option Pool

## Field Specifications

### Liquidation Preference

```json
{
  "liquidation_preference": {
    "multiple": 1.0,
    "participating": false,
    "cap": null,
    "seniority": "pari_passu"
  }
}
```

**Fields:**
- `multiple`: Decimal - liquidation preference multiple (e.g., 1.0x, 2.0x)
- `participating`: Boolean - whether participating in excess proceeds
- `cap`: Decimal - cap for participating preferred (null if uncapped)
- `seniority`: String - "senior", "pari_passu", or "junior"

### Anti-Dilution Protection

```json
{
  "anti_dilution": {
    "type": "broad_based_weighted_average",
    "denominator_includes_pool": true,
    "denominator_includes_treasury": false,
    "adjustment_threshold": 0.1
  }
}
```

**Fields:**
- `type`: String - "broad_based_weighted_average", "narrow_based_weighted_average", or "full_ratchet"
- `denominator_includes_pool`: Boolean - whether option pool included in denominator
- `denominator_includes_treasury`: Boolean - whether treasury shares included in denominator
- `adjustment_threshold`: Decimal - minimum price reduction to trigger adjustment

### Conversion Rights

```json
{
  "conversion_rights": {
    "automatic_conversion_triggers": ["qualified_ipo", "majority_vote"],
    "conversion_ratio": 1.0,
    "conversion_price": null,
    "forced_conversion_threshold": 0.5
  }
}
```

**Fields:**
- `automatic_conversion_triggers`: Array - triggers for automatic conversion
- `conversion_ratio`: Decimal - conversion ratio (default 1.0)
- `conversion_price`: Decimal - fixed conversion price (null if variable)
- `forced_conversion_threshold`: Decimal - threshold for forced conversion

### Vesting Schedule

```json
{
  "vesting_schedule": {
    "type": "time_based",
    "cliff_months": 12,
    "vesting_months": 48,
    "vested_shares": 0,
    "acceleration_triggers": ["change_of_control", "termination_without_cause"]
  }
}
```

**Fields:**
- `type`: String - "time_based", "performance_based", or "milestone_based"
- `cliff_months`: Integer - cliff period in months
- `vesting_months`: Integer - total vesting period in months
- `vested_shares`: Integer - currently vested shares
- `acceleration_triggers`: Array - triggers for vesting acceleration

### Voting Rights

```json
{
  "voting_rights": {
    "votes_per_share": 1.0,
    "class_voting": true,
    "protective_provisions": ["new_securities", "option_pool_increase", "merger"]
  }
}
```

**Fields:**
- `votes_per_share`: Decimal - number of votes per share
- `class_voting`: Boolean - whether class voting rights exist
- `protective_provisions`: Array - actions requiring class approval

### Pro Rata Rights

```json
{
  "pro_rata_rights": {
    "enabled": true,
    "percentage": null,
    "super_pro_rata": false,
    "super_pro_rata_multiple": 1.5,
    "fixed_percentage_maintenance": false,
    "fixed_percentage": 0.05
  }
}
```

**Fields:**
- `enabled`: Boolean - whether pro rata rights exist
- `percentage`: Decimal - specific percentage (null if based on ownership)
- `super_pro_rata`: Boolean - whether super pro rata rights exist
- `super_pro_rata_multiple`: Decimal - multiple for super pro rata
- `fixed_percentage_maintenance`: Boolean - whether fixed percentage maintenance exists
- `fixed_percentage`: Decimal - fixed percentage to maintain

## Advanced Features

### Anti-Dilution Calculations

#### Broad-Based Weighted Average

```
New Conversion Price = Old Conversion Price × (A + (C / Old Conversion Price)) / (A + (C / New Issue Price))

Where:
- A = Pre-money fully diluted shares (as defined in charter)
- C = New money raised
- Old Conversion Price = Current conversion price
- New Issue Price = Price per share in new round
```

#### Full-Ratchet

```
New Conversion Price = min(Old Conversion Price, New Issue Price)
```

### Liquidation Preference Stacking

1. **Senior Preferred**: Highest priority, paid first
2. **Pari Passu Preferred**: Same priority, paid pro rata
3. **Junior Preferred**: Lower priority, paid after senior
4. **Common Stock**: Residual, paid last

### Participation Rights

#### Non-Participating Preferred
- Receives liquidation preference OR as-converted common, whichever is greater

#### Participating Preferred
- Receives liquidation preference PLUS pro rata share of remaining proceeds

#### Capped Participating Preferred
- Receives liquidation preference PLUS pro rata share until cap multiple reached

### Pay-to-Play Provisions

If an investor doesn't participate in a down round:
- Conversion to common stock (shadow series)
- Loss of liquidation preference
- Loss of anti-dilution protection

## Validation Rules

### Required Field Validation

1. **Event ID**: Must be unique across all events
2. **Event Clock Sequence**: Must be sequential and unique
3. **Security Class**: Must be valid enum value
4. **Investment Amount**: Must be positive decimal
5. **Price Per Share**: Must be positive decimal
6. **Dates**: Must be valid ISO date format

### Cross-Field Dependencies

1. **RoundClose**: `post_money_valuation` must equal `pre_money_valuation + new_money`
2. **SecurityIssue**: If `investment_amount` provided, `price_per_share` must be provided
3. **Exercise**: `exercise_price` must be positive
4. **Conversion**: `conversion_price` must be positive
5. **Transfer**: `shares_transferred` must be positive

### Business Logic Validation

1. **Share Counts**: Cannot exceed authorized shares
2. **Valuations**: Must be consistent within rounds
3. **Vesting**: Cannot vest more shares than granted
4. **Exercise**: Cannot exercise more shares than granted
5. **Transfer**: Cannot transfer more shares than owned

## Mathematical Specifications

### Share Calculation Formulas

#### Investment-Based Share Calculation
```
Shares = Investment Amount / Price Per Share
```

#### Conversion Share Calculation
```
Converted Shares = Principal Amount / Conversion Price
```

#### Anti-Dilution Adjustment
```
Adjusted Shares = Original Shares × (Old Conversion Price / New Conversion Price)
```

#### Vesting Calculation
```
Vested Shares = Total Shares × min(1.0, (Months Vested / Total Vesting Months))
```

#### Pro Rata Allocation
```
Pro Rata Shares = Holder Ownership % × New Round Shares
```

### Excel Formula Examples

#### Dynamic Share Calculation
```excel
=IF(SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Stakeholder], $A3, tbl_Issuances[Round], $B1) > 0, 
   SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Stakeholder], $A3, tbl_Issuances[Round], $B1), 
   IF(SUMIFS(tbl_Issuances[PricePerShare], tbl_Issuances[Stakeholder], $A3, tbl_Issuances[Round], $B1) > 0, 
      SUMIFS(tbl_Issuances[InvestmentAmount], tbl_Issuances[Stakeholder], $A3, tbl_Issuances[Round], $B1) / 
      SUMIFS(tbl_Issuances[PricePerShare], tbl_Issuances[Stakeholder], $A3, tbl_Issuances[Round], $B1), 
      0))
```

#### Anti-Dilution Adjustment
```excel
=IF(AND(OldConversionPrice > NewIssuePrice, AntiDilutionType = "full_ratchet"), 
   NewIssuePrice, 
   IF(AntiDilutionType = "broad_based_weighted_average", 
      OldConversionPrice * (PreMoneyShares + (NewMoney / OldConversionPrice)) / (PreMoneyShares + (NewMoney / NewIssuePrice)), 
      OldConversionPrice))
```

#### Liquidation Preference Calculation
```excel
=IF(Participating = TRUE, 
   MIN(LiquidationPreference, CapMultiple * InvestmentAmount) + 
   (OwnershipPercentage * MAX(0, Proceeds - TotalLiquidationPreferences)), 
   MAX(LiquidationPreference, OwnershipPercentage * Proceeds))
```

## Implementation Notes

### Backward Compatibility

All existing JSON files remain valid. New fields are optional and have sensible defaults.

### Extensibility

The schema supports future instrument types through:
- Additional `security_class` values
- New event types
- Extended payload structures
- Additional nested objects

### Deterministic Processing

Events are processed in `event_clock_seq` order to ensure deterministic results.

### Error Handling

- Missing required fields result in validation errors
- Invalid field values are rejected with specific error messages
- Malformed JSON is handled gracefully with detailed error reporting

This comprehensive schema enables the Cap Table Generator to handle any type of investment round, from simple founder grants to complex multi-series preferred structures with sophisticated rights and preferences.
