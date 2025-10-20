from __future__ import annotations

from pathlib import Path

from core.config import PolicyConfig
from core.event_clock import now_iso
from core.event_store import JsonEventStore
from core.state import LedgerSnapshot
from core.state import reduce_to_snapshot
from models.enums import EventType
from models.events import Event
from models.events import EventMetadata


def make_event(idx: int) -> Event:
    meta = EventMetadata(
        source_doc_hash="h0",
        created_by="tester",
        created_at=now_iso(),
        event_clock_iso=now_iso(),
        event_clock_seq=idx,
    )
    return Event(
        event_id=f"e{idx}",
        event_type=EventType.ROUND_CLOSE,
        payload={"n": idx},
        meta=meta,
    )


def test_event_store_roundtrip(tmp_path: Path) -> None:
    store = JsonEventStore(tmp_path / "events.json")
    evs = [make_event(i) for i in range(3)]
    envelopes = store.append(evs)
    assert len(envelopes) == 3
    read_back = store.read_all()
    assert len(read_back) == 3
    # hashes match
    assert [e.hash for e in envelopes] == [e.hash for e in read_back]


def test_snapshot_determinism(tmp_path: Path) -> None:
    store = JsonEventStore(tmp_path / "events.json")
    evs = [make_event(i) for i in range(2)]
    env1 = store.append(evs)
    cfg = PolicyConfig()
    s1 = reduce_to_snapshot(env1, cfg)
    s2 = reduce_to_snapshot(env1, cfg)
    assert isinstance(s1, LedgerSnapshot)
    assert s1.reproducibility_hash == s2.reproducibility_hash

