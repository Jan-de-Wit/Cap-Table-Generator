from __future__ import annotations

from pathlib import Path

from core.config import PolicyConfig
from core.config import config_fingerprint
from core.config import resolve_config
from core.logging import get_logger
from core.logging import setup_logging


def demo() -> int:
    setup_logging()
    logger = get_logger(__name__)

    default = PolicyConfig()
    cfg = resolve_config(
        default=default.__dict__,
        charter_file=Path("charter_policy.json"),
        override={"treasury_method": "new_shares"},
    )
    fp = config_fingerprint(cfg)

    logger.info(
        "policy_config_resolved",
        extra={
            "anti_dilution_method": cfg.anti_dilution_method,
            "treasury_method": cfg.treasury_method,
            "rounding_policy": cfg.rounding_policy,
            "fingerprint": fp,
        },
    )
    print(f"Policy fingerprint: {fp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(demo())

