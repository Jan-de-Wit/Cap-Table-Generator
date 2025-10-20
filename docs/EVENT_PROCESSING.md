# Event Processing Documentation

This document describes how each of the 15 event types is processed by the Cap Table Generator.

## Event Processing Overview

Events are processed chronologically by `event_clock_seq` to ensure deterministic results. Each event type is handled by specific extractors that parse the payload and extract relevant data for Excel generation.

## Event Type Processing

### 1. RoundClose

**Extractor**: `EquityExtractor`  
**Purpose**: Establishes round parameters and context for subsequent security issuances.

**Processing**:
- Extracts round name, date, valuations, price per share
- Captures optional parameters (ESOP targets, anti-dilution settings, pro-rata flags)
- Sets current round context for subsequent SecurityIssue events
- Creates round parameter tables for Excel formulas

**Excel Impact**:
- Parameters sheet: Round-specific parameter tables
- Cap Table sheet: Round headers and columns
- Audit sheet: Round-by-round reconciliation

### 2. SecurityIssue

**Extractor**: `EquityExtractor`, `ConversionExtractor`  
**Purpose**: Issues equity securities, options, warrants, or other instruments.

**Processing**:
- **Equity instruments** (COMMON, PREFERRED, OPTION_*): Track shares issued, investment amounts, prices
- **Convertible instruments** (NOTE, SAFE_*): Extract principal, caps, discounts, conversion triggers
- **Warrants**: Track warrant shares, exercise prices, expiration dates
- Handle vesting schedules, liquidation preferences, voting rights

**Excel Impact**:
- Transactions sheet: All issuances logged
- Holdings sheet: Current holdings updated
- Convertibles sheet: Convertible instruments tracked
- Cap Table sheet: Share counts and ownership percentages

### 3. Exercise

**Extractor**: `ExerciseExtractor`  
**Purpose**: Exercise of stock options or warrants.

**Processing**:
- Track shares exercised, exercise price, exercise date
- Handle net exercise with tax withholding
- Update holder positions from options to equity
- Calculate exercise proceeds

**Excel Impact**:
- Transactions sheet: Exercise events logged
- Holdings sheet: Options reduced, equity increased
- Cap Table sheet: Ownership changes reflected

### 4. Conversion

**Extractor**: `ConversionExtractor`  
**Purpose**: Conversion of convertible securities into equity.

**Processing**:
- Process security_class_from → security_class_to
- Apply conversion_ratio and conversion_price
- Include accrued interest for notes
- Handle conversion triggers and timing

**Excel Impact**:
- Transactions sheet: Conversion events logged
- Convertibles sheet: Conversion details tracked
- Cap Table sheet: Converted shares added to ownership

### 5. Transfer

**Extractor**: `TransferExtractor`  
**Purpose**: Transfer of securities between parties.

**Processing**:
- Move shares from from_holder → to_holder
- Record transfer price and transfer type
- Track restrictions and compliance
- Maintain holder continuity

**Excel Impact**:
- Transactions sheet: Transfer events logged
- Holdings sheet: Holdings updated for both parties
- Cap Table sheet: Ownership transfers reflected

### 6. Repurchase

**Extractor**: `TransferExtractor`  
**Purpose**: Company repurchase of its own shares.

**Processing**:
- Reduce holder shares by repurchase amount
- Record repurchase price and reason
- Handle vesting acceleration
- Update company treasury

**Excel Impact**:
- Transactions sheet: Repurchase events logged
- Holdings sheet: Holder shares reduced
- Cap Table sheet: Total shares decreased

### 7. PoolIncrease

**Extractor**: `EquityExtractor`  
**Purpose**: Increase in employee stock option pool.

**Processing**:
- Add shares to ESOP pool
- Support pre_money vs post_money allocation
- Calculate pool percentage impact
- Track pool refresh events

**Excel Impact**:
- Transactions sheet: Pool increases logged
- Holdings sheet: ESOP holdings updated
- Cap Table sheet: Pool shares added
- Parameters sheet: ESOP parameters updated

### 8. Split

**Extractor**: `CorporateActionExtractor`  
**Purpose**: Stock split or reverse split event.

**Processing**:
- Apply split_ratio to all holdings
- Adjust prices inversely (reverse for strikes/conversions)
- Update adjustment_factor for future calculations
- Handle split date and effective timing

**Excel Impact**:
- Transactions sheet: Split events logged
- Holdings sheet: All share counts adjusted
- Cap Table sheet: Historical and current shares updated
- Parameters sheet: Price adjustments tracked

### 9. Redemption

**Extractor**: `TransferExtractor`  
**Purpose**: Redemption of securities by the company.

**Processing**:
- Remove redeemed shares from holder
- Record redemption price and reason
- Handle redemption date and timing
- Update company treasury

**Excel Impact**:
- Transactions sheet: Redemption events logged
- Holdings sheet: Holder shares reduced
- Cap Table sheet: Total shares decreased

### 10. TenderOffer

**Extractor**: `SpecialEventExtractor`  
**Purpose**: Company-led tender offer to purchase shares.

**Processing**:
- Track offer price and maximum shares
- Apply proration factor if oversubscribed
- Support offer period tracking
- Handle tender acceptance

**Excel Impact**:
- Transactions sheet: Tender offer events logged
- Holdings sheet: Participating holders updated
- Cap Table sheet: Share counts adjusted

### 11. ChangeOfControl

**Extractor**: `SpecialEventExtractor`  
**Purpose**: Change of control event (acquisition, merger, etc.).

**Processing**:
- Process transaction type and value
- Calculate per_share_value
- Apply acceleration triggers
- Handle acquirer information

**Excel Impact**:
- Transactions sheet: Change of control logged
- Waterfall sheet: Liquidation scenario triggered
- Audit sheet: Transaction validation

### 12. TokenGenerationEvent

**Extractor**: `SpecialEventExtractor`  
**Purpose**: Token generation event for Web3 companies.

**Processing**:
- Record token name, supply, price
- Link to equity holders via conversion
- Track utility rights and vesting
- Handle token economics

**Excel Impact**:
- Transactions sheet: Token generation logged
- Holdings sheet: Token holdings tracked
- Convertibles sheet: Token conversion rights

### 13. Forfeiture

**Extractor**: `SpecialEventExtractor`  
**Purpose**: Forfeiture of unvested securities.

**Processing**:
- Remove forfeited shares from holder
- Handle return_to_pool logic
- Track forfeiture reason
- Update vesting schedules

**Excel Impact**:
- Transactions sheet: Forfeiture events logged
- Holdings sheet: Holder shares reduced
- Cap Table sheet: Total shares decreased

### 14. Rebase

**Extractor**: `CorporateActionExtractor`  
**Purpose**: Rebase event for adjusting cap table structure.

**Processing**:
- Apply rebase_factor to affected security classes
- Adjust prices via price_adjustment
- Handle rebase reason and timing
- Update all related calculations

**Excel Impact**:
- Transactions sheet: Rebase events logged
- Holdings sheet: All affected holdings adjusted
- Cap Table sheet: Share counts and prices updated
- Parameters sheet: Adjustment factors tracked

### 15. Merge

**Extractor**: `CorporateActionExtractor`  
**Purpose**: Merge of security classes or series.

**Processing**:
- Combine from_security_class → to_security_class
- Apply merge_ratio for share conversion
- Handle merge date and reason
- Update security class mappings

**Excel Impact**:
- Transactions sheet: Merge events logged
- Holdings sheet: Security classes consolidated
- Cap Table sheet: Ownership consolidated
- Parameters sheet: Merge ratios tracked

## Data Flow

1. **Event Parsing**: Each event is parsed by relevant extractors based on event type
2. **Data Extraction**: Extractors pull relevant data from payloads into structured formats
3. **Data Combination**: All extracted data is combined for comprehensive processing
4. **Sheet Building**: Sheet builders create Excel sheets with formulas and formatting
5. **Cross-Sheet References**: Named ranges and table references link sheets together
6. **Audit Trail**: Formula-driven validation ensures data consistency

## Formula Integration

Each event type contributes to Excel formulas in different ways:

- **Lookup Formulas**: XLOOKUP and SUMIFS for data retrieval
- **Calculation Formulas**: Share calculations, conversions, anti-dilution
- **Validation Formulas**: Parity checks and consistency verification
- **Cross-Sheet References**: Named ranges linking related data

## Error Handling

- Missing required fields result in validation errors
- Invalid field values are rejected with specific error messages
- Malformed JSON is handled gracefully with detailed error reporting
- Formula errors are caught and handled with IFERROR statements

## Deterministic Processing

- Events processed in `event_clock_seq` order
- Same input JSON always produces identical Excel output
- Hash-based validation ensures data integrity
- Reproducible results across different environments
