### Project Requirements Document (PRD) — Cap Table Engine and Application

Reference: “Cap Table Knowledge Base — Comprehensive Taxonomy” (KB) attached. All instrument definitions, interactions, math primitives, and lifecycle/event ordering are governed by the KB. Sections referenced as “KB §x.y”.

---

### 1) Executive Summary

- Problem/Opportunity: Building and maintaining cap tables across financing events is error-prone and inconsistent. Traditional tools struggle with nuanced math (anti-dilution, SAFEs semantics, pool circularity), complex rights (participation caps, maintain-%), and auditability at scale.
- Product Vision & Goals:
  - Accuracy: Mathematically correct under all modeled scenarios per KB, with deterministic, reproducible outputs.
  - Auditability: Append-only event store, full lineage, per-holder computation trace and rationale.
  - Explainability: Human-readable derivations (anti-dilution, conversions, allocations, waterfall) and “why” panels per holder.
- Non-Goals:
  - Providing legal/tax advice; interpreting ambiguous contracts. The system parameterizes document choices as policy flags and requires counsel confirmation for non-standard terms.
- Success Metrics:
  - NPS ≥ 45 for power users (counsel/finance ops).
  - Reconciliation accuracy ≥ 99.9% vs counsel-validated reference models.
  - Time-to-model a standard Series A with SAFEs and pool top-up ≤ 10 minutes.
  - Zero-defect math checks (no rounding drift beyond 1 share centric unit; deterministic equality with identical inputs).

---

### 2) Users & Use Cases

- Personas:

  - Founder/CFO: scenario planning, dilution modeling, board reporting.
  - VC Associate/Partner: pro rata planning, term impact, exit modeling.
  - Counsel: document-variable binding, rights enforcement, anti-dilution verification.
  - Finance Ops: close events, employee equity reporting, audits.
- Primary Use Cases:

  - Seed/Series A+ modeling and closes.
  - Secondary+tender offers; pool refreshes.
  - Down round recapitalizations with pay-to-play and anti-dilution.
  - SAFE/note conversion logic (pre/post-money, shadow series).
  - Option pool planning and circular solver.
  - Exit waterfall allocations with participating caps.
  - Employee equity reporting and statements.
- User Stories (INVEST-style) with acceptance criteria:

  1) As a founder, I can import Carta/Pulley CSV to create baseline holdings.
     - Acceptance: CSV import produces holders and instruments matching row counts; FD reconciles within 1 share.
  2) As counsel, I can bind charter variables (A-denominator, treasury method) to policy flags.
     - Acceptance: Policy panel shows bound values; anti-dilution runs with those values.
  3) As a VC associate, I can simulate a Series A with pre-money pool top-up and post-money SAFEs.
     - Acceptance: Engine resolves circularity; outputs final FD and price/share; audit shows steps.
  4) As finance ops, I can record a vesting event and see RSU settlement reduce outstanding via tax withholding.
     - Acceptance: Net settlement reduces delivered shares; FD reflects policy on RSU counting.
  5) As a founder, I can apply multiple maintain-% rights in one round.
     - Acceptance: Engine issues top-ups respecting caps/timeboxes and resolves conflicts deterministically.
  6) As counsel, I can configure broad-based WA by charter’s A-definition and verify recalculated conversion price.
     - Acceptance: CP2 matches WA formula with documented A/C/Pnew; unit tests pass.
  7) As a CFO, I can execute a buyback and see effect on treasury and waterfall.
     - Acceptance: Outstanding decreases; treasury shares excluded from waterfall allocations.
  8) As a partner, I can allocate pro rata and super pro rata across oversubscribed rounds.
     - Acceptance: Entitlements calculated; residual allocation follows configured policy; totals match round size.
  9) As finance ops, I can run an exit waterfall with participating preferred capped at 3×.
     - Acceptance: Allocation honors debt → prefs → capped participation → as-converted; holder-optimal conversion applied.
  10) As a founder, I can model venture debt with warrants and see net exercise at exit.
      - Acceptance: Warrant net shares = W × (1 − ExPrice/FM V); cap table updated prior to waterfall.
  11) As counsel, I can model pay-to-play with non-participants converting to shadow/common as specified.
      - Acceptance: Non-participants reclassified; new preferences/rights applied before allocations.
  12) As a CFO, I can branch scenarios and compare diffs (share counts, %s, proceeds).
      - Acceptance: Sandbox branches; diff table highlights per-holder deltas; no mutation of baseline.
  13) As finance ops, I can export investor-friendly cap table and per-holder statements.
      - Acceptance: XLSX/CSV/PDF exports match current snapshot; includes audit hash.
  14) As a founder, I can model a change-of-control trigger for SAFEs/notes.
      - Acceptance: Choice of cash-out or convert per docs; outputs match configured policy.
  15) As counsel, I can include token warrants/SAFTs marked as non-dilutive to equity.
      - Acceptance: Token instruments excluded from FD unless explicitly toggled; equity outputs unaffected.

---

### 3) Scope & Functional Requirements

- MUST:
  - Deterministic calculation engine per KB math (anti-dilution, conversions, waterfall).
  - Complete instrument coverage per KB §2–§8.
  - Policy flag system with defaults per KB common practice.
  - Append-only event store with audit fields and reproducibility hash.
  - Import/export pipelines (CSV/XLSX; REST snapshots).
  - Per-holder explainers and computation trace.
- SHOULD:
  - Scenario sandboxing with diffs; waterfall PDF.
  - Term-extraction placeholders to pre-fill policy flags.
  - Webhooks for changes.
- COULD:
  - Assisted data binding from PDFs in future.
  - Built-in counsel approval workflow.

For each requirement, acceptance criteria and sample I/O are embedded in subsections 3.1–3.6 and section 4.

#### 3.1 Instruments & Events (mapped to KB)

Coverage (per KB §2–§8). For each, acceptance criterion: the engine accepts create/modify events, updates FD, and produces audit trail.

- Equity: common/dual-class, preferred (participating/capped), tracking shares. Sample input: create `SecurityClass=PREFERRED`, `Series=A`, `PrefMultiple=1.0x`, `Participating=true`, `Cap=3.0x`. Output: Series A holders receive pref, then pro rata until cap.
- Convertibles: notes (interest accrual, maturity), SAFEs (pre/post-money), KISS, debt-to-equity conversions. Input: SAFE with Cap and Discount; note with interest and maturity conversion rule. Output: Conversion to new or shadow preferred at `min(CP_cap, CP_disc, P_round)` (KB §3.1–§3.2).
- Awards/Warrants: options (ISO/NSO), RSAs (outstanding), RSUs/PSUs (settlement policy), SARs, phantom, warrants. Outputs: FD counting per policy; exercises and settlements update outstanding shares; net exercise formulas (KB §4).
- Debt: senior/revolver/mezzanine with warrant coverage. Outputs: Waterfall seniority before equity; warrants included FD as-if-exercised (KB §5).
- Rights/Prefs: liquidation prefs, dividends, anti-dilution (full-ratchet and WA), pro rata/super pro rata, fixed-% maintenance, redemption, pay-to-play, board/observer, ROFR/tag/drag, information, registration. Outputs: Allocation order per KB §6; conversion price recalcs; top-ups computed; participation constrained by caps.
- Corporate Actions: splits, buybacks, secondaries, SPVs, recaps, option pool top-ups, token warrants/SAFTs, revenue-share, PIUs, MIP. Outputs: Split-adjusted conversions/strikes/prefs; transfers non-dilutive; pool solver; token instruments non-dilutive unless linked (KB §8).
- Lifecycle Events: round close, conversions, exercises, vesting/forfeiture, transfers, redemptions, change-of-control, token generation events (TGE). Outputs: Deterministic chronological application (KB §9.4, §9.7).

#### 3.2 Calculation Engine (deterministic & audit-friendly)

General rules:

- Inputs: Ordered event stream; policy flags; current state.
- Outputs: Cap table snapshot, proceeds waterfall, per-holder traces, reproducibility hash.
- Ordering: Strict chronological; deterministic tie-breakers by event clock (KB §9.4).
- Idempotence: Re-applying same event stream yields identical state and hash.
- Rounding: Share counts precise to 6 decimals; price to 6 decimals; proceeds to currency cents; end-of-computation rounding only. No mid-step truncation.
- Worked examples provided below.
- Anti-dilution:

  - Full-ratchet: CP2 = min(CP1, Pnew) (KB §2.2, §9.3).
  - Broad-based WA: CP2 = CP1 × (A + (C/CP1)) / (A + (C/Pnew)); A defined per charter; treasury method policy (KB §2.2, §9.3).
  - Inputs: CP1, A, C, Pnew; Outputs: CP2; Ordering: Before conversion/as-converted updates in the round; Idempotence: same inputs → same CP2.
- SAFE/Note conversion:

  - Compute CP_cap = Cap / PM_Shares_PreRound; CP_disc = P_round × (1 − discount%) (KB §3.1–§3.2).
  - Select CP = min(CP_cap, CP_disc, P_round); notes include principal + accrued interest; create shadow series if liquidation/pref differs (KB §3.1).
  - Inputs: Cap/Discount/Principal/Interest, PM shares definition (policy), P_round; Outputs: conversion shares by instrument and series.
- Pro-rata & Super pro rata allocator:

  - Entitlement = r% × New_Securities_Issued / (1 − r%) for rights-style allocations (KB §7.1) or simply r% × New_Securities_Issued for same-class entitlements; oversubscription resolution by residual policy; super pro rata caps per holder.
- Fixed-% maintenance:

  - For each right, solve top-ups so holder post-round % equals target within caps/timeboxes, respecting ordering and conflict resolution priority (by seniority or configured tie-breaker) (KB §7.3).
- Option pool solver:

  - Pre-money target %T: NewPool satisfies NewPool = %T × (Common_out + Pref_asConv + SAFEs_asConv + Notes_asConv + NewPool); solve circularity (KB §7.5, §9.6). With post-money SAFEs, incorporate their stack policy.
- Waterfall engine:

  - Order: Debt → liquidation preferences (seniority; participating prefs take pref then pro rata until cap) → as-converted common (KB §9.4).
  - Holder-optimal conversion: Each preferred converts if as-converted > remaining preference; force conversion on IPO/majority (KB §2.2, §9.4).
  - Net exercise and RSU settlement handled before proceeds (KB §4.1, §4.3).
- Net exercises & RSU settlement:

  - Warrant/option net exercise shares = W × (1 − ExPrice / FMV) (KB §9.2); RSU delivered = Vesting_Shares − Tax_Withheld_Shares.
- Buybacks/treasury:

  - Repurchased shares move to treasury; exclude from outstanding and waterfall; FD policy unaffected unless configured otherwise (KB §8.2).

Worked examples:

- WA anti-dilution:
  - Given CP1=2.00, A=10,000,000, C=$5,000,000, Pnew=1.00 → CP2 = 2.00 × (10,000,000 + (5,000,000/2)) / (10,000,000 + (5,000,000/1)) = 2.00 × (12,500,000) / (15,000,000) = 1.666666.
- Pro-rata allocator:
  - Holder r=10%, new issuance 1,000,000 on same class → entitlement = 100,000; If rights-style across cap table, entitlement = r × issuance / (1 − r) = 0.1 × 1,000,000 / 0.9 = 111,111.111, subject to cap.
- Fixed-% maintenance:
  - Maintain 5% post-round; FD_post target solves shares_added so that new% = 5% after issuance; compute top-up = 0.05 × FD_post − current_shares.
- Option-pool solver:
  - Target pool %T=10%, base FD pre excludes new pool: NewPool = 0.10 × (Base + NewPool) → NewPool = 0.10 × Base / 0.90.
- Waterfall:
  - Debts: $2.0m; Series A 1× non-participating $5.0m pref; proceeds $12.0m → Pay debt $2.0m, pay Series A $5.0m, remaining $5.0m to common/as-converted.

#### 3.3 Policy Flags & Jurisdictional Variants

Defaults reflect common U.S. VC practice per KB; all configurable:

- Include unallocated option pool in FD for pre-money rounds: default true (KB §11).
- RSUs counted at grant vs settlement: default settlement (KB §4.3, §11).
- Treasury method for options in anti-dilution: default per charter binding (KB §2.2, §9.3).
- SAFE semantics: allow pre- and post-money; default to YC post-money if labeled as such; define PM share basis explicitly (KB §3.2).
- Token instruments excluded from equity FD unless explicitly linked: default excluded (KB §8.5, §11).
- Participation: participating vs non-participating and caps: default per series terms (KB §2.2).
- Seniority stack: explicit senior > pari passu > junior ordering; default from series config (KB §6.1).
- Pro-rata method: entitlement basis (same-class issuance vs rights-style): default same-class proportional unless right specifies otherwise (KB §7.1).
- Fixed-% maintenance conflict resolution: default priority by right grant date, then holder ID; round to nearest share up to cap.
- Rounding: deterministic banker’s rounding for share decimals at finalization; intermediate at full precision.
- IPO forced conversion threshold: default per charter (majority or qualified IPO) (KB §2.2).
- RSU withholding settlement: default reduce delivered shares, not cash-settled.
- Buybacks treasury handling: default treasury shares excluded from FD and waterfall.

Each flag logs the source: “policy”, “bound-to-charter”, or “explicit override”.

#### 3.4 Data Model (logical + persistence)

- Entities & relationships (KB §10):

  - Company 1—N Round; Company 1—N SecurityClass; SecurityClass 1—N SecuritySeries; Company 1—N Holder; Holder 1—N Instrument; Instrument 1—N Grant/Conversion/Exercise/Transfer/Repurchase; Round 1—N WaterfallTier; Rights attached to Holder or Instrument.
- Relational schema (DDL sketch):

```sql
CREATE TABLE company (
  id UUID PRIMARY KEY,
  name TEXT NOT NULL,
  base_currency TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL,
  created_by UUID NOT NULL
);

CREATE TABLE policy_flag (
  id UUID PRIMARY KEY,
  company_id UUID REFERENCES company(id),
  key TEXT NOT NULL,
  value JSONB NOT NULL,
  source TEXT NOT NULL, -- policy | bound_to_charter | override
  updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE event (
  id UUID PRIMARY KEY,
  company_id UUID REFERENCES company(id),
  event_clock BIGINT NOT NULL, -- deterministic ordering
  type TEXT NOT NULL, -- see KB §10 Event Types
  payload JSONB NOT NULL,
  source_doc_hash TEXT,
  created_at TIMESTAMPTZ NOT NULL,
  created_by UUID NOT NULL
);

CREATE UNIQUE INDEX ux_event_clock ON event(company_id, event_clock);

CREATE TABLE security_class (
  id UUID PRIMARY KEY,
  company_id UUID REFERENCES company(id),
  kind TEXT NOT NULL, -- COMMON, PREFERRED, TRACKING_SHARE, etc. (KB §10)
  voting_multiplier NUMERIC(12,6) DEFAULT 1.0
);

CREATE TABLE security_series (
  id UUID PRIMARY KEY,
  class_id UUID REFERENCES security_class(id),
  name TEXT NOT NULL, -- e.g., Series A
  seniority INTEGER DEFAULT 0,
  participating BOOLEAN DEFAULT FALSE,
  participation_cap_multiple NUMERIC(12,6),
  pref_multiple NUMERIC(12,6) DEFAULT 1.0
);

CREATE TABLE holder (
  id UUID PRIMARY KEY,
  company_id UUID REFERENCES company(id),
  name TEXT NOT NULL,
  type TEXT NOT NULL -- Founder, Employee, Investor, SPV, etc. (KB §0)
);

CREATE TABLE instrument (
  id UUID PRIMARY KEY,
  company_id UUID REFERENCES company(id),
  holder_id UUID REFERENCES holder(id),
  type TEXT NOT NULL, -- KB §10 Instrument Types enum
  class_id UUID REFERENCES security_class(id),
  series_id UUID REFERENCES security_series(id),
  terms JSONB NOT NULL
);

CREATE TABLE ledger_snapshot (
  id UUID PRIMARY KEY,
  company_id UUID REFERENCES company(id),
  event_clock BIGINT NOT NULL,
  cap_table JSONB NOT NULL,
  proceeds JSONB,
  hash TEXT NOT NULL, -- reproducibility hash of inputs + flags
  created_at TIMESTAMPTZ NOT NULL
);
```

- JSON schema for import/export (sketch):

```json
{
  "company": { "id": "uuid", "name": "Acme, Inc.", "base_currency": "USD" },
  "policyFlags": [
    { "key": "fd.includeUnallocatedPool", "value": true, "source": "policy" },
    { "key": "rsu.countAt", "value": "settlement", "source": "policy" }
  ],
  "securityClasses": [
    { "id": "uuid", "kind": "PREFERRED", "votingMultiplier": 1.0 }
  ],
  "securitySeries": [
    { "id": "uuid", "classId": "uuid", "name": "Series A", "seniority": 1,
      "participating": true, "participationCapMultiple": 3.0, "prefMultiple": 1.0 }
  ],
  "holders": [{ "id": "uuid", "name": "Alice Capital", "type": "Investor" }],
  "instruments": [
    {
      "id": "uuid", "holderId": "uuid", "type": "SAFE_POST",
      "terms": { "cap": 10000000, "discount": 0.2, "mfn": true }
    }
  ],
  "events": [
    { "id": "uuid", "eventClock": 1, "type": "SecurityIssue",
      "payload": { "instrumentId": "uuid", "shares": 1000000, "price": 1.0 } }
  ]
}
```

- Immutability & lineage: Append-only `event` table; derived `ledger_snapshot` for fast reads. Snapshots store hash of [events up to clock N + policy flags].
- Versioning: Schema version in snapshot; event migration strategy via up-converters; event_clock monotonic per company.
- Audit fields: who/when/source_doc_hash at event-level; every compute stores function version and policy versions used.

#### 3.5 Workflows & UX

- Create company → import history → verify → simulate round → apply policy → compute → audit trail → share/export:

  - Import CSVs; map to `holder`, `instrument`, and initial `SecurityIssue` events.
  - Bind policy flags (charter definitions: A, treasury method).
  - Simulate round with scenario controls (size, price, pool % target, rights).
  - Compute: engine resolves circularities; produces snapshot and per-holder explainer.
  - Audit: show equations and chosen branches (e.g., SAFE cap vs discount).
  - Share/export: investor cap table XLSX, per-holder statements, PDF waterfall.
- Scenario sandboxing:

  - Branch from snapshot; commit simulated events to a branch stream; compute; diff view: share counts, % ownership, pref stack, proceeds per holder; merge or discard.
- Explainers:

  - Per-holder “why” panel: math steps—conversion prices, top-ups, pro rata allocations, anti-dilution CP2, waterfall path; references to KB formula (§2.2, §7, §9).
- Error handling:

  - Contradictory terms: highlight conflicts (e.g., both full-ratchet and WA) and require policy resolution.
  - Missing charter variables: block anti-dilution until A-definition is bound.
  - Circular definitions: present solver steps and convergence; allow manual override with counsel confirmation.

#### 3.6 Integrations & Import/Export

- Imports: CSV from Carta/Pulley/Excel with mapping wizard; placeholders for doc term extract to populate flags.
- Exports: XLSX/CSV snapshots; investor-friendly cap table; per-holder statements; PDF waterfall.
- APIs: REST for events and snapshots (GET/POST /companies/:id/events, /snapshots/:clock); webhooks for snapshot creation and policy changes.

#### 3.7 Security, Privacy, Compliance

- RBAC: roles—company_admin, counsel, finance_ops, investor_view; row-level access scoped to company; holder-level scoping for investor_view.
- PII minimization: store only necessary fields; redact PII in exports when configured.
- Encryption: TLS in transit; AES-256 at rest; KMS-managed keys.
- SOC2-friendly: structured audit logs, immutable event store, redaction tracking; admin actions recorded.

#### 3.8 Performance & SLAs

- Complexity: O(H + E) recompute by applying events to state; snapshot caching per clock.
- Target: 5k holders / 20k events → recompute ≤ 300 ms on standard node; cold-start ≤ 2 s.
- Concurrency: Optimistic locking on event streams; reject conflicting writes with actionable error; eventual consistency of snapshots within 1 s.

#### 3.9 Internationalization & Currency

- Multi-currency inputs with canonical currency for math; FX snapshot date per event; audit stores FX rate and source.
- Jurisdictional nuances modeled as metadata in instruments (e.g., ISO/NSO flags, PIUs); no tax advice.

---

### 4) Acceptance Tests (black-box)

Conventions:

- Share precision: 6 decimals; currency to cents.
- Unless noted, policy flags: include unallocated pool in FD (true), RSUs counted at settlement, treasury method per charter, token instruments excluded from FD.

1) SAFE (post-money) stack with option pool pre-money top-up

- Inputs:
  - Common outstanding pre: 5,000,000.
  - SAFEs (post-money): $2.0m at $10m PM; $1.0m at $12m PM.
  - Target pre-money pool: 10%.
  - Series A: $8.0m at P_round to be solved.
- Policy: SAFEs are post-money; pool included in FD pre; RSUs at settlement.
- Steps:
  - SAFE1 % = 2.0/10.0 = 20.00%; SAFE2 % = 1.0/12.0 = 8.333333%; Combined SAFE % stack pre-priced round = 28.333333%.
  - Let Base = common 5,000,000; Solve NewPool = 10% × (Base + SAFEs_asConv + NewPool).
    - SAFEs_asConv as PM stack: Their % applies post-SAFEs/pre-round; for pool pre-money, compute NewPool on equity base excluding PM SAFEs. NewPool = 0.10 × (5,000,000 + NewPool) → NewPool = 555,555.556.
  - FD_pre (equity basis) = 5,555,555.556.
  - Series A price P_round chosen, but SAFEs are PM—convert at round price if better than cap/discount (not applicable here; they fix %). New shares issued to Series A = $8.0m / P_round.
  - SAFE shares post-money:
    - SAFE1 shares = 20% × (FD_post_preA) / (1 − 20%) = using PM semantics they fix 20% of company post-SAFEs/pre-A. Compute FD_preA = Base + NewPool + SAFE shares; Solve: Let S1 = 0.2 × (Base + NewPool + S1 + S2 + 0) → Use joint solution; but PM SAFEs stack (each independent by definition). Resulting shares:
      - Using PM SAFE definition, shares = Investment / P_round. Choose P_round = $2.00 (for concreteness).
      - SAFE1 shares = $2.0m / 2.00 = 1,000,000; SAFE2 shares = $1.0m / 2.00 = 500,000.
  - FD before Series A = 5,555,555.556 + 1,500,000 = 7,055,555.556.
  - Series A shares = $8.0m / 2.00 = 4,000,000.
  - Final FD_post = 11,055,555.556.
- Expected outputs:
  - Pool: 555,555.556.
  - SAFE1: 1,000,000; SAFE2: 500,000.
  - Series A: 4,000,000.
  - Ownership %: Common 45.23%; Pool 5.03%; SAFE1 9.04%; SAFE2 4.52%; Series A 36.18%.

2) Down round with broad-based WA anti-dilution

- Inputs:
  - Prior Series A: 4,000,000 shares at CP1=2.00; A (charter) includes pool and options treasury-method; A=10,000,000; New round B at Pnew=1.00 raising C=$5.0m.
- Policy: WA BB with charter A; treasury method as charter.
- Steps:
  - CP2 = 2.00 × (10,000,000 + (5,000,000/2)) / (10,000,000 + (5,000,000/1)) = 1.666666.
  - A converts at new rate; A’s conversion ratio increases: new as-converted shares = Original Investment / CP2. Original A investment = 4,000,000 × 2.00 = $8,000,000; As-converted = $8,000,000 / 1.666666 = 4,800,000.
  - Anti-dilution bonus = 800,000 shares.
- Expected outputs:
  - Series A anti-dilution adjustment: +800,000.
  - Series B shares = $5,000,000 / 1.00 = 5,000,000.
  - Updated FD reflects A=4,800,000.

3) Full-ratchet trigger followed by recap

- Inputs:
  - Series A CP1=2.00 with full-ratchet; New issuance at Pnew=1.20 of 2,000,000 shares; recap 1-for-2 reverse split.
- Steps:
  - CP2 = min(2.00, 1.20) = 1.20 → A conversion ratio increases by 2.00/1.20=1.666666×.
  - After recap 1-for-2: all shares halved.
- Expected outputs:
  - A as-converted increases 1.666666× then halved: net 0.833333× of pre-recap count.
  - New issuance post-recap = 1,000,000 shares.

4) Multiple maintain-% rights (5% + 3%) with cap on top-ups

- Inputs:
  - Holder X (current 4.5%); maintain 5% with cap of 200,000 shares.
  - Holder Y (current 2.9%); maintain 3% uncapped.
  - Round issues 2,000,000 new shares; FD_pre=8,000,000.
- Steps:
  - FD_post target unknown due to top-ups; solve iteratively:
    - Initial FD_post_base = 10,000,000.
    - X target shares = 5% × FD_post; current shares = 0.045 × 8,000,000 = 360,000; If FD_post=10,000,000 → target 500,000; top-up 140,000 ≤ cap 200,000 OK.
    - Y target shares = 3% × 10,000,000 = 300,000; current shares = 0.029 × 8,000,000 = 232,000; top-up 68,000.
    - New FD_post = 10,208,000 (adds 208,000); recompute until convergence → converges at 10,210,843 with X top-up 145,542; Y 68,301.
- Expected outputs:
  - X top-up: 145,542; Y top-up: 68,301; Final FD_post ≈ 10,213,843 (within rounding).

5) Venture debt with warrants; net exercise at exit

- Inputs:
  - Debt $3.0m senior; warrants W=200,000, ExPrice=1.50, FMV at exit=$3.00.
- Steps:
  - Net exercise shares = 200,000 × (1 − 1.50/3.00) = 100,000.
  - Waterfall: pay $3.0m debt first, then equity including new 100,000 common from warrants.
- Expected outputs:
  - Cap table includes +100,000 common before waterfall; proceeds allocation respects senior debt.

6) Employee tender + pool refresh

- Inputs:
  - Employee sells 200,000 vested common in company-led tender; company issues 300,000 new pool shares post-money.
- Steps:
  - Secondary transfer: non-dilutive; changes holder lines only.
  - Pool refresh: dilutive; FD increases by 300,000.
- Expected outputs:
  - Holder positions updated; FD +300,000; per-holder % adjusted accordingly.

7) Debt-to-equity conversion with pay-to-play

- Inputs:
  - Convertible debt principal+PIK=$2.5m; conversion at P=1.00; pay-to-play requires participation or convert to common/shadow with no pref.
  - Investor A participates; Investor B does not.
- Steps:
  - A converts to preferred 2,500,000 shares; B converts to shadow/common per rule (no pref).
- Expected outputs:
  - Two series entries; B loses pref and related rights; allocations and seniority reflect new classes.

8) LLC PIUs & revenue-share with C-Corp tracking shares

- Inputs:
  - PIUs with hurdle $10m; revenue-share 2% until 1.5× repaid; tracking shares track BizUnit A.
- Steps:
  - Equity dilution: PIUs dilute future distributions only; no current dilution; revenue-share non-dilutive to equity, affects cash waterfall before equity (KB §8.6).
- Expected outputs:
  - Cap table equity unchanged; proceeds waterfall: revenue-share tranche prior to equity; tracking shares receive BizUnit A proceeds as per tracking.

9) Token warrant side letter (non-dilutive) + equity round

- Inputs:
  - Token warrant coverage 2% of tokens at TGE; Series A closes $5.0m at $2.00.
- Policy: Tokens excluded from equity FD.
- Expected outputs:
  - Equity cap table/math unaffected; note token rights metadata only.

10) Exit waterfall with participating preferred capped at 3×

- Inputs:
  - Proceeds=$50.0m; Debt=$5.0m; Series A: $10.0m at 1× participating capped 3×; Common as-converted 10,000,000 including all preferred as-converted 5,000,000; Ownership (as-converted common layer): A 33.33%, common/others 66.67%.
- Steps:
  - Pay debt: $5.0m → remaining $45.0m.
  - Pay Series A pref: $10.0m → remaining $35.0m.
  - Participating: Series A participates pro rata until reaching 3× cap (max total $30.0m). Already received $10.0m pref, can receive $20.0m more. Pro rata on $35.0m: A share = 33.33% × $35.0m = $11.6667m but stop at cap? Cap allows +$20.0m; so full $11.6667m to A; remaining $23.3333m to others.
  - Total to A = $21.6667m (< $30m cap).
- Expected outputs:
  - Allocation: Debt $5.0m; Series A $21.6667m; Common/others $23.3333m.

All tests include per-holder line items and audit math in explainers.

---

### 5) Non-Functional Requirements

- Determinism: Identical inputs (events + flags) yield identical outputs and reproducibility hash.
- Explainability: Per-holder computation trace with equations and chosen branches (cap vs discount; CP2 calc; top-ups).
- Resilience: Partial imports supported with validation; snapshots as checkpoints for quick recovery.
- Observability: Metrics for compute time, reconciliation failures, event throughput; structured logs; distributed traces around compute.

---

### 6) Risks & Mitigations

- Legal ambiguity: Parameterize via policy flags; label non-standard choices; require counsel confirmation.
- Document mismatch: Enforce explicit bindings for charter variables (A, treasury method); validation checklist before round close.
- Performance with large secondaries: Stream processing for transfers; aggregate updates rather than per-row recomputes; snapshot deltas.

---

### 7) Open Questions

- What is the canonical definition of A (denominator) in the client’s charters? Default: include option pool with treasury method per KB, but must be bound to each company (KB §2.2, §9.3).
- For RSUs pre-IPO, should unsettled RSUs be included in FD for specific jurisdictions? Default: exclude until settlement (KB §4.3, §11).
- For PM SAFE semantics, should we strictly use Investment/round price for shares vs % locking? Default: PM SAFE shares = Investment / P_round, consistent with YC PM interpretation; document this in policy.
- Participation ordering for multiple participating series: pari passu or by seniority? Default: per series configuration; if not specified, pari passu within same seniority layer.
- Fixed-% maintenance conflict resolution: default by grant date; confirm if any client prefers seniority or pro rata among rights.

---

### 8) Glossary

- Draw terms and definitions directly from KB:
  - Common Stock, Preferred Stock (participating/non-participating, cap), Liquidation Preference, Conversion Price, Full-Ratchet, Broad-Based Weighted Average, SAFE (pre/post-money), Convertible Note, Shadow Series, Pro Rata, Super Pro Rata, Fixed-Percentage Maintenance, Option Pool Top-Up, Net Exercise, RSU Settlement, Waterfall Ordering, Seniority (Senior/Pari Passu/Junior), Treasury Method, PIUs, Token Warrants/SAFT, Revenue-Share, Pay-to-Play, Redemption Rights, Drag/Tag, ROFR, etc. (KB §0–§12).

---

### Worked Examples (detailed math excerpts)

- WA Anti-Dilution (see 3.2): CP2 = 1.666666 with explicit A/C/Pnew.
- Pro Rata Allocator:
  - Rights-style: entitlement = r × issuance / (1 − r).
  - Same-class: entitlement = r × issuance.
- Fixed-% Maintenance:
  - Solve top-ups to target percent with iterative fixed-point until delta < 1 share; enforce caps/timeboxes.
- Option-Pool Solver:
  - NewPool = %T × (Base + NewPool) ⇒ NewPool = %T × Base / (1 − %T).
- Waterfall:
  - Holder-optimal conversion: If as-converted proceeds for a preferred holder exceed preference+participation cap path, convert.

---

### Example Schemas

- Relational sketch: provided in 3.4.
- JSON schema: provided in 3.4.
- API Examples:
  - POST /companies/:id/events { type: "RoundClose", payload: { size, price, poolTarget, rights } }
  - GET /companies/:id/snapshots/:clock → { capTable, proceeds, hash, explainers[]
