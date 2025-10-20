# Implementation Plan for Cap Table Engine & Application

Reference docs: `Documentation/PRD.md`, `Documentation/Cap_Table_Knowledge_Base.md`, `Documentation/Style Guide.md`.
Principles: functional core, deterministic math, append-only events, auditable Excel exports, minimal deps per `Style Guide.md`.

---

## Overview

Goal: Build a production-grade, mathematically correct, auditable cap-table system that ingests financing events and outputs deterministic cap tables and waterfalls under all scenarios, parameterized by documented policy flags.

Phases (6):
- Phase 0 – Setup & Architecture
- Phase 1 – Core Data Models & Event Store
- Phase 2 – Calculation Engine (Cap Table & Waterfall)
- Phase 3 – Imports/Exports & APIs
- Phase 4 – UI/UX (Streamlit) & Excel Audit Workbooks
- Phase 5 – Testing, Compliance, Observability, and Launch

Readiness scoring: each phase maintains
- Tasks checklist (binary)
- % Complete = tasks_completed / total_tasks
- Readiness Score (0–100%) = min(100, floor(% Complete × quality_gate_factor)), where quality_gate_factor ∈ {0.7, 0.85, 1.0} depending on passing required gates (lint/tests/perf). Gates defined per phase below.

---

## Phase 0 – Setup & Architecture

### Objectives
- Establish repository, environment, coding standards, and high-level architecture per `Style Guide.md` and `PRD.md`.
- Define policy-flag framework and configuration binding to charter variables (A, treasury method) per KB.

### Tasks & Deliverables
- [ ] Repo scaffolding: `models/`, `core/`, `io/`, `ui/`, `tests/`, `docs/`
- [ ] Tooling: formatting, lint, type checks (Python ≥3.10), CI pipeline
- [ ] Logging baseline (structured); config system for policy flags with sources (policy/charter/override)
- [ ] Deterministic numeric policy: Decimal for currency, rounding rules
- [ ] Event clock spec and snapshot versioning strategy
- [ ] Security baseline (secrets handling, minimal PII)

### Technical Components
- Python stdlib, pandas, decimal; no extra deps beyond `Style Guide.md`
- Configuration loader with precedence: default → charter-binding → override

### Key Dependencies
- `Documentation/PRD.md` sections 3.3, 3.4 (policy flags, data model)

### Completion Criteria
- CI green; coding standards in place; policy config resolvable; sample run prints policy set and hash inputs

### Risks & Mitigations
- Ambiguous charter bindings → mitigation: schema for binding and validation checklist

### Progress Metrics
| Metric | Target | Current | Status |
|---------|---------|----------|--------|
| Lint/type checks | 0 errors | 0 | ⏳ |
| CI pipeline | Enabled | – | ⏳ |

Quality gates: lint=pass, types=pass → factor 0.85; add CI passing → 1.0

---

## Phase 1 – Core Data Models & Event Store

### Objectives
- Implement logical model and relational persistence sketch from `PRD.md` and KB §10.
- Append-only event stream with deterministic `event_clock`; snapshots for fast reads.

### Tasks & Deliverables
- [ ] Dataclasses/enums for entities: Company, Holder, SecurityClass/Series, Instrument, Rights
- [ ] Event types (KB §10): RoundClose, SecurityIssue, Exercise, Conversion, Transfer, Repurchase, PoolIncrease, Split, Redemption, TenderOffer, ChangeOfControl, TokenGenerationEvent
- [ ] Event store: append-only JSON events with `source_doc_hash`, `created_by`, `created_at`, `event_clock`
- [ ] Snapshot model: `ledger_snapshot` with reproducibility hash
- [ ] JSON import/export schemas (draft) aligned to PRD §3.4
- [ ] Validation layer: schema & referential checks

### Technical Components
- `models/` dataclasses, `io/` for import/export, `core/state.py` for reducers

### Key Dependencies
- Phase 0 standards; KB §10 entities/enums

### Completion Criteria
- Create/read events; derive snapshot deterministically; hash includes events+flags

### Risks & Mitigations
- Event schema drift → versioning and up-converters

### Progress Metrics
| Metric | Target | Current | Status |
|---------|---------|----------|--------|
| Event write/read latency | < 5 ms | – | ⏳ |
| Snapshot generation | Deterministic | – | ⏳ |

Quality gates: schema validated (0 critical), deterministic snapshot round-trip → factor 1.0

---

## Phase 2 – Calculation Engine (Cap Table & Waterfall)

### Objectives
- Implement deterministic math per KB §9 and PRD §3.2 with per-holder traces.

### Tasks & Deliverables
- [ ] Anti-dilution module: full-ratchet and broad-based WA with explicit A/C/Pnew; treasury method policy
- [ ] SAFE/note conversion engine: CP_cap, CP_disc, selection, interest accrual, shadow series
- [ ] Pro rata & super pro rata allocator; oversubscription handling
- [ ] Fixed-% maintenance solver with caps/timeboxes, conflict resolution
- [ ] Option pool solver (pre- vs post-money), circularity with PM SAFEs
- [ ] Waterfall engine: debt → prefs (participation/caps) → as-converted; holder-optimal conversion; forced conversion triggers
- [ ] Net exercise & RSU settlement (net share delivery)
- [ ] Buyback/treasury effects
- [ ] Rounding/precision policy and idempotence checks

### Technical Components
- `core/anti_dilution.py`, `core/convertibles.py`, `core/allocators.py`, `core/pool_solver.py`, `core/waterfall.py`, `core/rounding.py`

### Key Dependencies
- Phase 1 models; policy flags from Phase 0; KB §2–§9

### Completion Criteria
- Unit tests for PRD §4 acceptance scenarios (at least 10) pass with exact expected numbers
- Per-holder explainer objects available

### Risks & Mitigations
- Circular solvers non-convergent → fallback closed-form for pool; damped iterations for multi-rights; user override with audit note

### Progress Metrics
| Metric | Target | Current | Status |
|---------|---------|----------|--------|
| Engine determinism | 100% repeatable | – | ⏳ |
| Acceptance tests | 10/10 pass | – | ⏳ |
| Compute time | ≤ 300 ms @ 5k/20k | – | ⏳ |

Quality gates: 10/10 black-box tests pass + perf SLA → factor 1.0

---

## Phase 3 – Imports/Exports & APIs

### Objectives
- Robust ingestion from CSV (Carta/Pulley/Excel) and API surfaces for events/snapshots; export XLSX/CSV and PDF waterfall (value-only; formulas in Phase 4).

### Tasks & Deliverables
- [ ] CSV mappers and schema validators; reconciliation report
- [ ] REST API: POST/GET events; GET snapshots; webhooks on snapshot creation/policy change
- [ ] Exporters: CSV/XLSX cap table, per-holder statements; stub PDF waterfall (optional)
- [ ] FX snapshots support and currency normalization

### Technical Components
- `io/import_csv.py`, `io/export_csv.py`, `io/api.py`

### Key Dependencies
- Phase 1 models; Phase 2 engine

### Completion Criteria
- Round-trip import→compute→export preserves totals within 1 share / 1 cent

### Risks & Mitigations
- Vendor CSV variance → pluggable column maps and strict validation

### Progress Metrics
| Metric | Target | Current | Status |
|---------|---------|----------|--------|
| Import validation errors | 0 critical | – | ⏳ |
| API latency (snapshot) | < 200 ms | – | ⏳ |

Quality gates: import validators pass on golden samples; API integration tests pass → factor 1.0

---

## Phase 4 – UI/UX (Streamlit) & Excel Audit Workbooks

### Objectives
- Provide scenario UI and auditable Excel with mirrored formulas per `Style Guide.md` §5.

### Tasks & Deliverables
- [ ] Streamlit app: sidebar policy flags, inputs; main: results, explainers; download buttons
- [ ] Caching: `@st.cache_data` / `@st.cache_resource`
- [ ] Excel export with xlsxwriter: Data/Calc/Report/Audit sheets; tables, named ranges, structured refs
- [ ] Formula parity checks (Audit sheet) and visible “Formula parity” status
- [ ] Toggle “Include formulas” (default on) and engine selection (xlsxwriter/openpyxl)

### Technical Components
- `ui/app.py`, `io/excel_export.py` (per Style Guide examples)

### Key Dependencies
- Phase 2 engine; Phase 3 exporters

### Completion Criteria
- Workbook opens with formulas evaluating to “OK” on Audit; Streamlit demo generates downloadable XLSX

### Risks & Mitigations
- Excel engine differences → primary xlsxwriter; fallback openpyxl with notes

### Progress Metrics
| Metric | Target | Current | Status |
|---------|---------|----------|--------|
| Excel audit checks | 100% OK | – | ⏳ |
| UI latency (compute) | ≤ 300 ms | – | ⏳ |

Quality gates: audit checks all OK; UI e2e tested → factor 1.0

---

## Phase 5 – Testing, Compliance, Observability, and Launch

### Objectives
- Harden system with tests, SOC2-friendly logging, RBAC, and performance SLOs; prepare launch.

### Tasks & Deliverables
- [ ] Unit tests ≥ 90% for core; integration tests for acceptance suite; golden datasets
- [ ] RBAC roles: company_admin, counsel, finance_ops, investor_view; row-level access model
- [ ] PII minimization and encryption (in transit/at rest metadata)
- [ ] Observability: metrics (compute time, reconciliation), structured logs, traces
- [ ] Backups/snapshots and recovery drills; checkpointing
- [ ] Release notes and runbooks; initial production dataset migration plan

### Technical Components
- `tests/` suites; logging/metrics adapters; RBAC enforcement in API layer

### Key Dependencies
- All prior phases

### Completion Criteria
- All acceptance tests green in CI; observability dashboards live; RBAC enforced in APIs

### Risks & Mitigations
- Performance regressions → continuous perf tests; snapshot caching

### Progress Metrics
| Metric | Target | Current | Status |
|---------|---------|----------|--------|
| Core coverage | ≥ 90% | – | ⏳ |
| Snapshot p95 | ≤ 300 ms | – | ⏳ |
| Security review | Passed | – | ⏳ |

Quality gates: coverage≥90%, p95≤300ms, security review passed → factor 1.0

---

## Progress Tracker (Global)

Readiness computation (per phase):
- % Complete = tasks_completed / total_tasks
- Gates passed = {lint/types/CI, determinism, acceptance tests, perf, audit checks, security}
- Readiness Score = floor(% Complete × quality_gate_factor × 100)

| Phase | Description | % Complete | Gates Passed | Readiness Score | Dependencies | Status |
|--------|--------------|------------|--------------|-----------------|--------------|---------|
| 0 | Setup & Architecture | 0% | lint/types | 0 | None | ⏳ |
| 1 | Core Data Models & Event Store | 0% | determinism | 0 | 0 | ❌ |
| 2 | Calculation Engine | 0% | acceptance/perf | 0 | 1 | ❌ |
| 3 | Imports/Exports & APIs | 0% | integration | 0 | 1,2 | ❌ |
| 4 | UI/UX & Excel | 0% | audit parity | 0 | 2,3 | ❌ |
| 5 | Testing, Compliance, Observability, Launch | 0% | coverage/security | 0 | 0–4 | ❌ |

Notes:
- Dependencies indicate required prior phases; parallelizable tracks: Phase 3 (API stubs) and Phase 4 (UX shell) can start after Phase 1 stabilizes interfaces.

---

## Cross-Phase Checklists

- Performance: O(H+E) recompute target ≤ 300 ms @ 5k holders / 20k events (PRD §3.8)
- Determinism: identical inputs → identical outputs + hash (PRD §5)
- Explainability: per-holder traces and Excel audit parity OK
- Security: RBAC, PII minimization, encryption at rest/in transit; audit logs
- Internationalization: multi-currency support with FX snapshot dates (PRD §3.9)

---

## Updating Progress

- Update each phase’s task checklist; recompute % Complete.
- Evaluate gates; set quality_gate_factor = 0.7 if core lint/types only, 0.85 when CI+determinism proven, 1.0 when phase-specific gates pass.
- Update Global Progress Tracker with new % Complete and Readiness Score.

---

## References
- `Documentation/PRD.md` (requirements, acceptance tests)
- `Documentation/Cap_Table_Knowledge_Base.md` (taxonomy and math)
- `Documentation/Style Guide.md` (stack, Excel audit patterns)
