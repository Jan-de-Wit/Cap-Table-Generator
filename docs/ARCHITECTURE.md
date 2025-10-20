# Architecture Overview

- Functional core (pure logic in `core/`) and imperative shell (I/O in `io/`, UI in `ui/`).
- Deterministic results with explicit `PolicyConfig` and `Decimal` numeric policy.
- Append-only events with `EventClock` and reproducible `SnapshotVersion` hashes.

## Directories
- `models/`: dataclasses/enums (entities, events)
- `core/`: numeric policy, config, reducers, engines
- `io/`: import/export, Excel helpers, APIs
- `ui/`: Streamlit app
- `tests/`: unit/integration tests

## Determinism
- All money and share math uses `decimal.Decimal` with ROUND_HALF_UP
- Hash inputs (events + config fingerprint) to assert reproducibility

## Config Precedence
- default → charter-binding (JSON) → override (in-memory)
