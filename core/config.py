from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from collections.abc import MutableMapping
from dataclasses import dataclass
from dataclasses import field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class PolicyConfig:
    """Policy flags controlling financial computations.

    Values represent selected policies; sources track provenance per flag.
    """

    # Example flags (extend in later phases)
    anti_dilution_method: str = "broad_based_wa"  # or "full_ratchet"
    treasury_method: str = "new_shares"  # or "net_share_settlement"
    rounding_policy: str = "ROUND_HALF_UP"

    # Provenance of values: default | charter | override
    sources: Mapping[str, str] = field(default_factory=dict)


def _load_json_file(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {}
    data: dict[str, Any] = json.loads(path.read_text())
    return data


def resolve_config(
    *,
    default: Mapping[str, Any] | None = None,
    charter_file: Path | None = None,
    override: Mapping[str, Any] | None = None,
) -> PolicyConfig:
    """Resolve policy config with precedence: default → charter → override.

    Each source overwrites prior values; returns immutable PolicyConfig with source map.
    """
    merged: MutableMapping[str, Any] = {}
    sources: MutableMapping[str, str] = {}

    def apply(source: Mapping[str, Any], label: str) -> None:
        for key, value in source.items():
            merged[key] = value
            sources[key] = label

    if default:
        apply(default, "default")
    if charter_file:
        apply(_load_json_file(charter_file), "charter")
    if override:
        apply(override, "override")

    default_cfg = PolicyConfig()
    return PolicyConfig(
        anti_dilution_method=str(
            merged.get("anti_dilution_method", default_cfg.anti_dilution_method)
        ),
        treasury_method=str(merged.get("treasury_method", default_cfg.treasury_method)),
        rounding_policy=str(merged.get("rounding_policy", default_cfg.rounding_policy)),
        sources=dict(sources),
    )


def config_fingerprint(config: PolicyConfig) -> str:
    """Stable fingerprint of the config for audit trails."""
    payload = {
        "anti_dilution_method": config.anti_dilution_method,
        "treasury_method": config.treasury_method,
        "rounding_policy": config.rounding_policy,
    }
    blob = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()

