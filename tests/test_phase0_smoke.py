from __future__ import annotations

from decimal import Decimal
from pathlib import Path

from core.config import PolicyConfig
from core.config import config_fingerprint
from core.config import resolve_config
from core.event_clock import compute_snapshot_hash
from core.event_clock import next_clock
from core.numeric import quantize_money
from core.numeric import quantize_shares
from core.numeric import to_decimal


def test_config_precedence(tmp_path: Path) -> None:
    default = {"anti_dilution_method": "full_ratchet", "treasury_method": "new_shares"}
    charter = tmp_path / "charter.json"
    charter.write_text('{"treasury_method": "net_share_settlement"}')
    override = {"rounding_policy": "ROUND_HALF_UP"}

    cfg = resolve_config(default=default, charter_file=charter, override=override)
    assert cfg.anti_dilution_method == "full_ratchet"
    assert cfg.treasury_method == "net_share_settlement"
    assert cfg.rounding_policy == "ROUND_HALF_UP"
    assert "treasury_method" in cfg.sources


def test_config_fingerprint_stable() -> None:
    cfg1 = PolicyConfig()
    cfg2 = PolicyConfig()
    assert config_fingerprint(cfg1) == config_fingerprint(cfg2)


def test_numeric_quantization() -> None:
    assert quantize_money(to_decimal("1.005")) == Decimal("1.01")
    assert quantize_shares(to_decimal("100.1234567")) == Decimal("100.123457")


def test_event_clock_monotonic() -> None:
    c0 = next_clock(None)
    c1 = next_clock(c0)
    assert c1.iso_timestamp == c0.iso_timestamp
    assert c1.sequence == c0.sequence + 1


def test_snapshot_hash_changes() -> None:
    h1 = compute_snapshot_hash(events_blob=b"e1", config_blob=b"c1")
    h2 = compute_snapshot_hash(events_blob=b"e1", config_blob=b"c2")
    assert h1 != h2

