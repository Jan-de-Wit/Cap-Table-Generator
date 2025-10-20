from __future__ import annotations
# isort: skip_file

from collections.abc import Iterable
from pathlib import Path

from core.auth import Principal
from core.auth import can_get_snapshot
from core.auth import can_read_events
from core.auth import can_write_events
from core.config import PolicyConfig
from core.event_store import JsonEventStore
from core.logging import get_logger
from core.metrics import time_call
from core.state import LedgerSnapshot
from core.state import reduce_to_snapshot
from capio.export_csv import export_events_csv
from capio.export_csv import export_snapshot_csv
from capio.import_csv import import_events_csv
from models.events import Event
from models.events import EventEnvelope


def post_events(
    store_path: Path,
    events: Iterable[Event],
    principal: Principal,
) -> list[EventEnvelope]:
    if not can_write_events(principal.role):
        raise PermissionError("not authorized to write events")
    store = JsonEventStore(store_path)
    logger = get_logger(__name__)
    envelopes = store.append(list(events))
    logger.info("events_appended", extra={"count": len(envelopes), "user": principal.user_id})
    return envelopes


def get_events(store_path: Path, principal: Principal) -> list[EventEnvelope]:
    if not can_read_events(principal.role):
        raise PermissionError("not authorized to read events")
    store = JsonEventStore(store_path)
    return store.read_all()


def get_snapshot(
    store_path: Path,
    config: PolicyConfig,
    principal: Principal,
) -> LedgerSnapshot:
    if not can_get_snapshot(principal.role):
        raise PermissionError("not authorized to get snapshot")
    store = JsonEventStore(store_path)
    envelopes = store.read_all()
    snapshot, t = time_call(lambda: reduce_to_snapshot(envelopes, config))
    get_logger(__name__).info(
        "snapshot_built",
        extra={"as_of_events": snapshot.as_of_events, "seconds": t.seconds},
    )
    return snapshot


def import_events_from_csv(
    store_path: Path,
    csv_path: Path,
    principal: Principal,
) -> list[EventEnvelope]:
    events = import_events_csv(csv_path)
    return post_events(store_path, events, principal)


def export_all_to_csv(
    store_path: Path,
    out_dir: Path,
    config: PolicyConfig,
    principal: Principal,
) -> None:
    out_dir.mkdir(parents=True, exist_ok=True)
    envs = get_events(store_path, principal)
    export_events_csv(envs, out_dir / "events.csv")
    snap = reduce_to_snapshot(envs, config)
    export_snapshot_csv(snap, out_dir / "snapshot.csv")

