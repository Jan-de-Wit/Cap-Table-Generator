from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from decimal import Decimal


@dataclass(frozen=True)
class FxSnapshot:
    as_of: date
    base: str
    rates: dict[str, Decimal]


def convert(amount: Decimal, from_ccy: str, to_ccy: str, fx: FxSnapshot) -> Decimal:
    if from_ccy == to_ccy:
        return amount
    if from_ccy != fx.base:
        # Convert to base first
        amount = amount / fx.rates[from_ccy]
    return amount * fx.rates[to_ccy]

