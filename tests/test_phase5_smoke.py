from __future__ import annotations

from pathlib import Path

from capio.api import get_events
from capio.api import import_events_from_csv
from core.auth import Principal
from core.auth import Role


def test_rbac_write_protection(tmp_path: Path) -> None:
    store = tmp_path / "events.json"
    csv_path = tmp_path / "in.csv"
    csv_path.write_text("event_id,event_type,payload_json,source_doc_hash,created_by\ne1,RoundClose,{},h,u\n")
    # investor_view cannot write
    principal = Principal(user_id="u2", role=Role.INVESTOR_VIEW)
    try:
        import_events_from_csv(store, csv_path, principal)
        assert False, "expected PermissionError"
    except PermissionError:
        pass


def test_get_events_allowed(tmp_path: Path) -> None:
    store = tmp_path / "events.json"
    # reading allowed for all roles (smoke)
    principal = Principal(user_id="u3", role=Role.INVESTOR_VIEW)
    assert isinstance(get_events(store, principal), list)

