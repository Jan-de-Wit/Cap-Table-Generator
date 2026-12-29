# Product Requirements Document — Cap Table Engine Rebuild

## 1. Executive Summary

This document outlines the requirements for rebuilding the Cap Table Generator system from first principles. The current system processes JSON-based equity structure data to generate Excel cap table outputs. The rebuild will replace the JSON input model with a SQL-backed schema, improving correctness, extensibility, and maintainability while making future changes to equity instruments and rules safer and clearer.

**What is being built:** A production-grade cap table calculation engine with SQL persistence, event-driven architecture, and a clear separation between domain logic, calculations, and presentation.

**Why a rebuild is required:** The current JSON-based system has architectural limitations that make it difficult to:
- Maintain audit trails and historical changes
- Support concurrent editing or multiple scenarios
- Add new equity instruments without extensive refactoring
- Validate complex business rules across temporal relationships
- Scale to handle large cap tables or frequent updates
- Provide deterministic, testable calculation logic independent of Excel generation

**High-level goals:**
1. Replace JSON input with normalized SQL schema
2. Implement event-driven cap table logic with immutable event history
3. Separate calculation engine from presentation layer
4. Enable extensibility for new instruments and rules
5. Provide auditability and versioning capabilities
6. Maintain correctness guarantees through explicit validation

---

## 2. Problem Statement

### 2.1 Limitations of Current JSON-Based System

**Data Model Issues:**
- **No temporal tracking:** JSON represents a single snapshot with no history of changes
- **Implicit ordering:** Round ordering is implicit in array position, making it fragile
- **Nested structure:** Instruments nested within rounds create tight coupling
- **No referential integrity:** Holder names and class names are strings without foreign key constraints
- **No versioning:** Cannot track changes over time or support multiple scenarios

**Business Logic Issues:**
- **JSON structure leaks into calculations:** Formula generation depends on JSON structure (e.g., round indices, nested instrument arrays)
- **Mixed concerns:** Domain logic, calculation logic, and Excel generation are intertwined
- **Hard to test:** Calculations cannot be tested independently of Excel generation
- **Implicit assumptions:** Round ordering, conversion timing, and valuation mechanics are implicit in code flow
- **Difficult to extend:** Adding new instrument types requires changes across validation, formulas, Excel generation, and business rules

**Calculation Issues:**
- **Excel-first design:** Calculations generate Excel formulas rather than computing values directly
- **No intermediate results:** Cannot inspect calculation steps or intermediate values
- **Circular dependencies:** Some calculations depend on Excel's iterative calculation engine
- **Limited validation:** Cannot validate calculations without generating Excel files

**Operational Issues:**
- **No audit trail:** Cannot see who changed what and when
- **No concurrent editing:** Single JSON file cannot support multiple users
- **No rollback:** Cannot revert to previous states
- **Performance limitations:** Entire JSON must be loaded and validated for any operation

---

## 3. Goals & Non-Goals

### 3.1 Goals

**Correctness:**
- Deterministic calculations with explicit, testable logic
- Comprehensive validation at data entry and calculation stages
- Clear error messages pointing to specific data issues
- Support for all current equity instruments (common, preferred, SAFE, CLA, convertible notes, ESOP)

**Extensibility:**
- Plugin architecture for new instrument types
- Configurable business rules without code changes
- Support for jurisdiction-specific rules (US, EU, etc.)
- Multiple cap table "views" (pre-money, post-money, as-converted, etc.)

**Maintainability:**
- Clear separation of concerns (domain, persistence, calculations, presentation)
- Comprehensive test coverage for calculation logic
- Self-documenting code with explicit domain models
- Minimal coupling between components

**Performance:**
- Efficient queries for cap table snapshots at any point in time
- Incremental calculation updates (only recalculate what changed)
- Support for cap tables with 1000+ stakeholders and 50+ rounds
- Sub-second response times for common queries

**Auditability:**
- Complete event history with timestamps and user attribution
- Ability to reconstruct cap table state at any historical point
- Change tracking with before/after values
- Support for scenario modeling (what-if analysis)

### 3.2 Non-Goals

**Out of Scope (Initial Release):**
- Real-time collaboration features (can be added later)
- Web-based UI (focus on API and calculation engine)
- Multi-company management (single company per database instance)
- Advanced reporting beyond cap table views
- Integration with external systems (accounting, legal, etc.)
- Mobile applications
- Offline mode or sync capabilities

**Explicitly Excluded:**
- Backward compatibility with existing JSON format (migration tool will be provided)
- Excel generation as primary output (will be optional export format)
- Support for non-equity instruments (debt, warrants, etc.) in initial release
- Multi-currency support (single currency per cap table)

---

## 4. Functional Requirements

### 4.1 Supported Equity Instruments

**Common Stock:**
- Fixed share allocations
- Target percentage allocations (absolute or top-up)
- Pro-rata rights (standard and super)
- Anti-dilution protection (percentage-based)

**Preferred Stock:**
- Valuation-based issuance (pre-money or post-money basis)
- Multiple series (Seed, Series A, Series B, etc.)
- Liquidation preferences
- Conversion rights (automatic or optional)
- Pro-rata rights
- Anti-dilution protection (full ratchet, weighted average, percentage-based)

**SAFE (Simple Agreement for Future Equity):**
- Investment amount
- Discount rate
- Valuation cap (pre-conversion, post-conversion own, post-conversion total)
- Conversion trigger (equity financing, liquidity event, etc.)
- Pro-rata rights

**Convertible Notes:**
- Principal amount
- Interest rate (simple, compound yearly/monthly/daily, or none)
- Payment date and expected conversion date
- Discount rate
- Valuation cap (same options as SAFE)
- Conversion trigger
- Pro-rata rights

**ESOP (Employee Stock Option Pool):**
- Target percentage of fully diluted shares
- Reserved shares (unissued)
- Option grants with vesting schedules (future enhancement)
- Pool top-ups in subsequent rounds

**CLA (Convertible Loan Agreement):**
- Similar to convertible notes with jurisdiction-specific variations
- Interest accrual rules
- Conversion mechanics

### 4.2 Event Handling

**Issuance Events:**
- Record new share issuances with date, holder, class, quantity, and terms
- Support for multiple instruments in a single round
- Track pre-money and post-money valuations
- Record price per share

**Conversion Events:**
- Convert SAFEs/notes to equity at trigger events
- Apply discount and valuation cap logic
- Calculate accrued interest for convertible notes
- Record conversion date and resulting share allocation

**Pro-Rata Exercise Events:**
- Record pro-rata participation in subsequent rounds
- Support full and partial exercise
- Calculate additional shares based on standard or super pro-rata rights

**Anti-Dilution Adjustment Events:**
- Calculate and record anti-dilution share adjustments
- Support full ratchet, narrow-based weighted average, broad-based weighted average, and percentage-based methods
- Apply adjustments retroactively to affected instruments

**Pool Top-Up Events:**
- Record ESOP pool top-ups in subsequent rounds
- Calculate shares needed to maintain target percentage

**Round Events:**
- Mark round closing dates
- Record round-level parameters (valuation, price per share, etc.)
- Link instruments to rounds

### 4.3 Cap Table Views and Outputs

**Pre-Money Cap Table:**
- Shareholdings before a specific round
- Fully diluted share count excluding new round issuances
- Ownership percentages based on pre-money fully diluted shares

**Post-Money Cap Table:**
- Shareholdings after a specific round
- Includes all new issuances from the round
- Ownership percentages based on post-money fully diluted shares

**As-Converted Cap Table:**
- Shows all preferred shares converted to common
- Useful for understanding economic ownership
- Excludes liquidation preferences

**Fully Diluted Ownership:**
- Includes all outstanding shares, options, warrants, and convertible instruments
- Multiple views: as-converted, as-if-exercised, etc.
- Configurable assumptions for unvested options and unconverted instruments

**Round Progression View:**
- Shows ownership evolution across rounds
- Start → New → Total columns for each round
- Highlights dilution effects

**Export Formats:**
- Excel workbook (maintains current format for compatibility)
- CSV for data analysis
- JSON for API consumption
- PDF reports (future enhancement)

---

## 5. Non-Functional Requirements

### 5.1 Correctness

**Calculation Accuracy:**
- All calculations must match industry-standard formulas
- Rounding rules must be consistent and documented
- Handle edge cases (zero valuations, 100% ownership, etc.)
- Support for fractional shares (configurable precision)

**Validation:**
- Schema validation at data entry
- Business rule validation (ownership percentages sum to 100%, etc.)
- Temporal validation (events must be in chronological order)
- Referential integrity (holders, classes, rounds must exist)

**Determinism:**
- Same inputs must always produce same outputs
- No reliance on random numbers or system time (except for timestamps)
- Calculations must be idempotent (can be rerun safely)

### 5.2 Performance

**Response Times:**
- Cap table snapshot query: < 100ms for typical cap table (< 100 holders, < 20 rounds)
- Calculation update: < 500ms for incremental recalculation
- Excel export: < 2s for typical cap table

**Scalability:**
- Support cap tables with 1000+ stakeholders
- Support 100+ rounds
- Handle 10,000+ individual instruments
- Database queries must use indexes appropriately

**Resource Usage:**
- Memory usage should scale linearly with data size
- Database connection pooling for concurrent requests
- Efficient query patterns (avoid N+1 queries)

### 5.3 Auditability

**Event History:**
- All changes recorded as immutable events
- Events include: timestamp, user ID, event type, before/after values
- Events cannot be deleted or modified (only new correction events)

**Versioning:**
- Ability to view cap table state at any point in time
- Tag specific states as "versions" (e.g., "Q4 2024 Cap Table")
- Compare versions to see changes

**Attribution:**
- Track who created/modified each event
- Support for system-generated events (e.g., automatic conversions)
- Audit log export for compliance

### 5.4 Extensibility

**Plugin Architecture:**
- New instrument types can be added via plugins
- Instrument plugins define: data schema, validation rules, calculation logic
- No core code changes required for new instruments

**Configurable Rules:**
- Business rules stored in database or configuration files
- Rules can be enabled/disabled per company or jurisdiction
- Support for custom validation rules

**Multiple Views:**
- View definitions are separate from calculation logic
- New views can be added without changing calculations
- Views can have different assumptions (e.g., different vesting schedules)

---

## 6. Proposed Architecture

### 6.1 Logical Components

**Domain Layer:**
- Core domain models (Company, Stakeholder, Instrument, Event, etc.)
- Domain events (IssuanceEvent, ConversionEvent, etc.)
- Business rules and invariants
- No dependencies on persistence or presentation

**Persistence Layer:**
- SQL schema definitions
- Repository interfaces and implementations
- Database migrations
- Event sourcing infrastructure (optional but recommended)

**Calculation Engine:**
- Pure calculation functions (no side effects)
- Deterministic inputs and outputs
- Testable in isolation
- Supports incremental recalculation

**Validation Layer:**
- Schema validation
- Business rule validation
- Temporal validation
- Cross-entity validation

**API Layer:**
- RESTful API endpoints
- Request/response models
- Authentication and authorization
- Rate limiting and error handling

**Export Layer:**
- Excel generation (optional)
- CSV export
- JSON export
- Report generation

### 6.2 Component Responsibilities

**Domain Models:**
- Represent core business concepts
- Enforce invariants (e.g., ownership percentages sum to 100%)
- Define relationships between entities
- Immutable value objects where appropriate

**Event Store:**
- Record all changes as events
- Provide event replay capability
- Support event versioning
- Enable audit trail

**Calculation Engine:**
- Compute cap table state from events
- Generate intermediate calculation results
- Support multiple calculation strategies (eager vs lazy)
- Cache results when appropriate

**Repository Pattern:**
- Abstract database access
- Provide clean interface for domain layer
- Handle transactions
- Support query optimization

**Service Layer:**
- Orchestrate domain operations
- Coordinate between repositories and calculation engine
- Handle business workflows
- Manage transactions

---

## 7. Data Model Overview

### 7.1 Conceptual Model

**Core Entities:**

**Company:**
- Represents a single company with a cap table
- Has a unique identifier
- Contains metadata (name, incorporation date, jurisdiction, currency)
- Immutable once created (use events for changes)

**Stakeholder:**
- Represents a person or entity that can hold equity
- Has a unique identifier and name
- Can belong to groups (Founders, Investors, Employees, etc.)
- Has optional metadata (description, contact info)
- Immutable (new stakeholders added via events)

**Security Class:**
- Represents a type of security (Common Stock, Series A Preferred, etc.)
- Has a unique identifier and name
- Has properties (liquidation preference, conversion ratio, etc.)
- Defined per company
- Immutable (new classes added via events)

**Round:**
- Represents a financing round or corporate action
- Has a unique identifier, name, and date
- Has round-level parameters (valuation, price per share, etc.)
- Links to multiple instruments
- Immutable once closed (corrections via new events)

**Instrument:**
- Represents a specific equity instrument issued to a stakeholder
- Has a unique identifier
- References: stakeholder, security class, round
- Has instrument-specific properties (quantity, investment amount, terms, etc.)
- Immutable (changes via new events)

**Event:**
- Represents a change to the cap table
- Has a unique identifier, timestamp, and event type
- Contains event-specific data (JSON or structured columns)
- Links to related entities (instrument, round, etc.)
- Immutable (never modified or deleted)

### 7.2 SQL-Oriented Schema

**Reference Data Tables (Static):**

```sql
companies (
    id UUID PRIMARY KEY,
    name VARCHAR NOT NULL,
    incorporation_date DATE,
    jurisdiction VARCHAR,
    currency VARCHAR(3) DEFAULT 'USD',
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL
)

stakeholders (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL REFERENCES companies(id),
    name VARCHAR NOT NULL,
    group_name VARCHAR,
    description TEXT,
    created_at TIMESTAMP NOT NULL,
    UNIQUE(company_id, name)
)

security_classes (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL REFERENCES companies(id),
    name VARCHAR NOT NULL,
    type VARCHAR NOT NULL, -- 'common', 'preferred', 'safe', 'convertible_note', etc.
    liquidation_preference_multiple DECIMAL DEFAULT 1.0,
    conversion_ratio DECIMAL DEFAULT 1.0,
    created_at TIMESTAMP NOT NULL,
    UNIQUE(company_id, name)
)
```

**Transactional Tables (Event-Driven):**

```sql
rounds (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL REFERENCES companies(id),
    name VARCHAR NOT NULL,
    round_date DATE NOT NULL,
    calculation_type VARCHAR NOT NULL,
    valuation_basis VARCHAR, -- 'pre_money' or 'post_money'
    pre_money_valuation DECIMAL,
    post_money_valuation DECIMAL,
    price_per_share DECIMAL,
    created_at TIMESTAMP NOT NULL,
    UNIQUE(company_id, name)
)

instruments (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL REFERENCES companies(id),
    round_id UUID NOT NULL REFERENCES rounds(id),
    stakeholder_id UUID NOT NULL REFERENCES stakeholders(id),
    security_class_id UUID NOT NULL REFERENCES security_classes(id),
    instrument_type VARCHAR NOT NULL, -- 'fixed_shares', 'valuation_based', 'convertible', 'safe', etc.
    
    -- Common fields
    quantity DECIMAL, -- For fixed_shares
    investment_amount DECIMAL, -- For valuation_based, convertible, safe
    target_percentage DECIMAL, -- For target_percentage
    target_is_top_up BOOLEAN DEFAULT FALSE,
    
    -- Convertible/SAFE fields
    interest_rate DECIMAL,
    interest_type VARCHAR, -- 'simple', 'compound_yearly', etc.
    payment_date DATE,
    expected_conversion_date DATE,
    discount_rate DECIMAL,
    valuation_cap DECIMAL,
    valuation_cap_type VARCHAR, -- 'default', 'pre_conversion', etc.
    conversion_round_id UUID REFERENCES rounds(id),
    
    -- Pro-rata fields
    pro_rata_rights VARCHAR, -- 'standard', 'super', NULL
    pro_rata_percentage DECIMAL,
    
    -- Anti-dilution fields
    dilution_method VARCHAR, -- 'full_ratchet', 'weighted_average', etc.
    anti_dilution_rounds INTEGER, -- Number of rounds or NULL for infinite
    original_investment_round_id UUID REFERENCES rounds(id),
    
    created_at TIMESTAMP NOT NULL
)

-- Pro-rata allocations are separate instruments with pro_rata_type
pro_rata_allocations (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL REFERENCES companies(id),
    round_id UUID NOT NULL REFERENCES rounds(id),
    stakeholder_id UUID NOT NULL REFERENCES stakeholders(id),
    security_class_id UUID NOT NULL REFERENCES security_classes(id),
    pro_rata_type VARCHAR NOT NULL, -- 'standard' or 'super'
    pro_rata_percentage DECIMAL,
    exercise_type VARCHAR NOT NULL, -- 'full' or 'partial'
    partial_exercise_amount DECIMAL,
    partial_exercise_percentage DECIMAL,
    created_at TIMESTAMP NOT NULL
)

-- Anti-dilution allocations are separate instruments
anti_dilution_allocations (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL REFERENCES companies(id),
    round_id UUID NOT NULL REFERENCES rounds(id),
    stakeholder_id UUID NOT NULL REFERENCES stakeholders(id),
    security_class_id UUID NOT NULL REFERENCES security_classes(id),
    dilution_method VARCHAR NOT NULL,
    original_investment_round_id UUID NOT NULL REFERENCES rounds(id),
    anti_dilution_rounds INTEGER,
    created_at TIMESTAMP NOT NULL
)
```

**Event Sourcing Tables:**

```sql
events (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL REFERENCES companies(id),
    event_type VARCHAR NOT NULL, -- 'issuance', 'conversion', 'pro_rata_exercise', etc.
    entity_type VARCHAR NOT NULL, -- 'instrument', 'round', 'stakeholder', etc.
    entity_id UUID NOT NULL,
    event_data JSONB NOT NULL, -- Event-specific data
    user_id UUID,
    created_at TIMESTAMP NOT NULL,
    INDEX(company_id, created_at),
    INDEX(entity_type, entity_id)
)

event_versions (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL REFERENCES companies(id),
    version_name VARCHAR NOT NULL,
    event_id UUID NOT NULL REFERENCES events(id), -- Last event in this version
    description TEXT,
    created_at TIMESTAMP NOT NULL,
    UNIQUE(company_id, version_name)
)
```

**Derived/Calculated Tables (Materialized Views):**

```sql
cap_table_snapshots (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL REFERENCES companies(id),
    round_id UUID REFERENCES rounds(id), -- NULL for current state
    snapshot_date DATE NOT NULL,
    stakeholder_id UUID NOT NULL REFERENCES stakeholders(id),
    security_class_id UUID NOT NULL REFERENCES security_classes(id),
    shares_outstanding DECIMAL NOT NULL,
    shares_fully_diluted DECIMAL NOT NULL,
    ownership_percentage DECIMAL NOT NULL,
    calculated_at TIMESTAMP NOT NULL,
    INDEX(company_id, snapshot_date),
    INDEX(company_id, round_id)
)

calculation_cache (
    id UUID PRIMARY KEY,
    company_id UUID NOT NULL REFERENCES companies(id),
    cache_key VARCHAR NOT NULL, -- Deterministic key based on inputs
    cache_value JSONB NOT NULL,
    expires_at TIMESTAMP,
    created_at TIMESTAMP NOT NULL,
    UNIQUE(company_id, cache_key)
)
```

### 7.3 Data Relationships

**One-to-Many:**
- Company → Stakeholders
- Company → Security Classes
- Company → Rounds
- Company → Instruments
- Round → Instruments
- Stakeholder → Instruments (across rounds)
- Security Class → Instruments

**Many-to-Many (via Instruments):**
- Stakeholders ↔ Security Classes (through instruments)
- Rounds ↔ Stakeholders (through instruments)

**Temporal Relationships:**
- Events are ordered by `created_at` timestamp
- Rounds are ordered by `round_date`
- Cap table snapshots are point-in-time views

### 7.4 Data Storage vs Derivation

**Stored (Source of Truth):**
- Companies, stakeholders, security classes (reference data)
- Rounds (immutable once created)
- Instruments (immutable once created)
- Events (immutable event log)
- Pro-rata and anti-dilution allocations (separate tables)

**Derived On-the-Fly:**
- Current cap table state (computed from events)
- Ownership percentages (computed from shares and total)
- Fully diluted share counts (computed from all instruments)
- Conversion calculations (computed when needed)

**Materialized (Cached):**
- Cap table snapshots (pre-computed for performance)
- Calculation cache (intermediate results)
- Round progression views (pre-computed for Excel export)

---

## 8. Calculation & Rules Engine

### 8.1 Calculation Flow

**Input Processing:**
1. Receive event (issuance, conversion, etc.)
2. Validate event against schema and business rules
3. Store event in event log
4. Invalidate relevant cache entries

**State Computation:**
1. Load all events for company up to target date/round
2. Apply events in chronological order
3. Compute intermediate values (shares, valuations, etc.)
4. Calculate final state (ownership percentages, etc.)

**Validation:**
1. Check invariants (ownership sums to 100%, etc.)
2. Validate temporal constraints (events in order, etc.)
3. Validate business rules (pro-rata limits, etc.)
4. Return errors if validation fails

**Output Generation:**
1. Generate cap table snapshot
2. Calculate ownership percentages
3. Compute fully diluted shares
4. Return structured data (JSON, CSV, etc.)

### 8.2 Calculation Stages

**Stage 1: Base Share Calculation**
- Calculate shares for each instrument based on its type
- Fixed shares: use quantity directly
- Valuation-based: investment_amount / price_per_share
- Target percentage: solve for shares given percentage
- Convertible/SAFE: apply conversion logic (discount, cap)

**Stage 2: Interest Accrual (Convertible Notes)**
- Calculate days between payment_date and conversion_date
- Apply interest formula based on interest_type
- Add accrued interest to principal for conversion amount

**Stage 3: Pro-Rata Allocation**
- Identify stakeholders with pro-rata rights
- Calculate effective percentages (standard vs super)
- Solve for total shares after pro-rata: T = (P + B - C) / (1 - R)
- Calculate additional shares for each participant

**Stage 4: Anti-Dilution Adjustment**
- Identify instruments with anti-dilution protection
- Calculate adjusted conversion price based on method
- Calculate additional shares needed to maintain protection
- Apply adjustments retroactively

**Stage 5: Pool Top-Up (ESOP)**
- Calculate target pool size based on target_percentage
- Calculate current pool size
- Calculate shares needed for top-up
- Issue top-up shares

**Stage 6: Ownership Calculation**
- Sum shares by stakeholder and class
- Calculate total fully diluted shares
- Calculate ownership percentages
- Validate percentages sum to 100% (within rounding tolerance)

### 8.3 Deterministic Inputs

**For Each Calculation:**
- Company ID
- Target date or round ID
- Event history (all events up to target)
- Configuration (rounding rules, assumptions, etc.)

**No Dependencies On:**
- System time (except for timestamps in events)
- Random numbers
- External APIs
- User session state
- Presentation layer data

### 8.4 Validation and Invariant Checks

**Schema Validation:**
- Required fields present
- Data types correct
- Value ranges valid (percentages 0-1, etc.)
- Date formats valid

**Business Rule Validation:**
- Ownership percentages sum to 100% (within tolerance)
- Pro-rata percentages don't exceed limits
- Anti-dilution rounds are valid
- Conversion dates are after payment dates
- Valuations are positive

**Temporal Validation:**
- Events are in chronological order
- Rounds are in chronological order
- Conversion dates are after issuance dates
- No future-dated events (configurable)

**Referential Integrity:**
- Stakeholders exist
- Security classes exist
- Rounds exist
- Referenced rounds exist (for conversions, anti-dilution)

**Calculation Validation:**
- No division by zero
- No negative shares (except for cancellations)
- No circular dependencies
- Calculations complete successfully

### 8.5 What Should NEVER Depend on Presentation Logic

**Calculation Logic Must NOT:**
- Depend on Excel formula generation
- Use Excel-specific functions or references
- Rely on Excel's iterative calculation engine
- Generate Excel formulas as primary output
- Depend on sheet structure or cell positions
- Use Excel named ranges for calculation logic

**Instead:**
- Calculate values directly in application code
- Use standard mathematical formulas
- Generate Excel formulas only for export (optional)
- Keep calculation logic pure and testable
- Support multiple output formats without changing calculations

---

## 9. Migration Strategy (JSON → SQL)

### 9.1 Migration Approach

**Phase 1: Parallel Systems**
- Run new SQL system alongside existing JSON system
- Migrate data from JSON to SQL
- Validate outputs match between systems
- Gradually shift users to SQL system

**Phase 2: Data Migration**
- Parse existing JSON files
- Extract companies, stakeholders, security classes
- Extract rounds and instruments
- Generate events from historical data
- Validate migrated data

**Phase 3: Cutover**
- Switch API to use SQL backend
- Keep JSON import for backward compatibility
- Provide export to JSON for users who need it
- Deprecate JSON as primary format

### 9.2 Migration Tool

**JSON Parser:**
- Parse schema version 2.0 JSON files
- Validate against JSON schema
- Extract all entities and relationships
- Handle edge cases and data quality issues

**Event Generator:**
- Generate "issuance" events for each instrument
- Generate "round_closed" events for each round
- Preserve timestamps from round dates
- Generate synthetic user IDs for historical data

**Data Validation:**
- Compare JSON calculations with SQL calculations
- Flag discrepancies for manual review
- Generate migration report
- Support rollback if issues found

### 9.3 Key Risks During Migration

**Data Loss:**
- Risk: Information in JSON not captured in SQL schema
- Mitigation: Comprehensive mapping, validation reports, manual review

**Calculation Differences:**
- Risk: SQL calculations differ from JSON/Excel calculations
- Mitigation: Extensive testing, side-by-side comparison, tolerance for rounding differences

**Performance Issues:**
- Risk: SQL queries slower than JSON file reads
- Mitigation: Proper indexing, query optimization, caching

**User Disruption:**
- Risk: Users cannot access data during migration
- Mitigation: Parallel systems, gradual cutover, rollback plan

**Data Quality Issues:**
- Risk: Invalid data in JSON causes migration failures
- Mitigation: Pre-migration validation, error reporting, manual fixes

---

## 10. Open Questions & Future Extensions

### 10.1 Known Unknowns

**Vesting Schedules:**
- Current system does not model vesting schedules
- Question: How should vesting be represented in event model?
- Options: Separate vesting events, vesting schedule on instruments, both

**Option Grants:**
- Current system models ESOP as target percentage, not individual grants
- Question: Should we model individual option grants with strike prices?
- Impact: Significant schema and calculation changes

**Liquidation Preferences:**
- Current system tracks liquidation preference multiple but doesn't calculate waterfall
- Question: Should we implement full liquidation waterfall calculation?
- Complexity: High, requires understanding of all preference terms

**Multiple Scenarios:**
- Current system supports single cap table
- Question: How should we support what-if scenarios?
- Options: Separate scenario tables, event branching, both

**Jurisdiction-Specific Rules:**
- Current system is jurisdiction-agnostic
- Question: How should we handle different legal frameworks?
- Options: Plugin system, configuration tables, separate rule engines

### 10.2 Planned Extensibility Points

**Instrument Plugins:**
- Architecture supports adding new instrument types via plugins
- Plugin defines: schema, validation, calculation logic
- No core code changes required

**Business Rule Engine:**
- Rules stored in database or configuration
- Rules can be enabled/disabled per company
- Support for custom validation rules

**Calculation Strategies:**
- Support for different calculation methodologies
- E.g., different rounding rules, different fully-diluted definitions
- Configurable per company or per calculation

**View Definitions:**
- Views are separate from calculation logic
- New views can be added without changing calculations
- Views can have different assumptions

**Export Formats:**
- Export layer is separate from calculation engine
- New formats can be added easily
- Supports Excel, CSV, JSON, PDF (future)

**Event Types:**
- Event system is extensible
- New event types can be added
- Events can have custom data schemas

### 10.3 Future Enhancements

**Real-Time Collaboration:**
- Multiple users editing same cap table
- Conflict resolution
- Live updates

**Advanced Reporting:**
- Waterfall analysis
- Dilution analysis
- Scenario modeling
- Sensitivity analysis

**Integration:**
- Accounting system integration
- Legal document generation
- Investor portal
- Board reporting

**Performance:**
- Incremental calculation updates
- Distributed calculation (for very large cap tables)
- Caching strategies
- Query optimization

**Compliance:**
- Audit trail export
- Regulatory reporting
- Data retention policies
- GDPR compliance

---

## Appendix A: Glossary

**Cap Table:** A table showing the ownership structure of a company, including all shareholders and their respective ownership percentages.

**Fully Diluted Shares:** The total number of shares that would be outstanding if all convertible instruments were converted and all options/warrants were exercised.

**Pre-Money Valuation:** The company's valuation before a new investment round.

**Post-Money Valuation:** The company's valuation after a new investment round (pre-money + new investment).

**SAFE:** Simple Agreement for Future Equity - a convertible security that converts to equity upon a trigger event.

**Pro-Rata Rights:** Rights allowing investors to maintain their ownership percentage in subsequent rounds.

**Anti-Dilution Protection:** Provisions that protect investors from dilution in down rounds by adjusting their conversion price or share count.

**Liquidation Preference:** The right of preferred shareholders to receive a specified amount before common shareholders in a liquidation event.

**Vesting:** The process by which equity grants become exercisable over time.

**ESOP:** Employee Stock Option Pool - reserved shares for employee equity grants.

---

## Appendix B: References

- Current JSON Schema: `fastapi/captable/schemas/cap_table_schema.json`
- Current Validation Logic: `fastapi/captable/validation/`
- Current Calculation Formulas: `fastapi/captable/formulas/`
- Current Excel Generation: `fastapi/captable/excel/`
- Example JSON Files: `examples/`

---

**Document Version:** 1.0  
**Last Updated:** 2024  
**Author:** System Architecture Team  
**Status:** Draft for Review
