from __future__ import annotations

from decimal import Decimal

from core.numeric import MICROCENT
from core.numeric import SHARE_6DP


def round_money(amount: Decimal) -> Decimal:
    return amount.quantize(MICROCENT)


def round_shares(shares: Decimal) -> Decimal:
    return shares.quantize(SHARE_6DP)

