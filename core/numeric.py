from __future__ import annotations

from decimal import ROUND_HALF_UP
from decimal import Decimal
from decimal import getcontext
from typing import Final

# Configure global Decimal context for financial calculations.
# High precision to avoid cumulative rounding errors; quantize at boundaries.
getcontext().prec = 34  # ~128-bit decimal precision
getcontext().rounding = ROUND_HALF_UP


# Quantization units
CENT: Final[Decimal] = Decimal("0.01")
MICROCENT: Final[Decimal] = Decimal("0.000001")
SHARE_6DP: Final[Decimal] = Decimal("0.000001")


def to_decimal(value: int | float | str | Decimal) -> Decimal:
    """Convert a numeric input into Decimal safely.

    Never pass floats that were the result of prior binary operations; prefer str.
    """
    if isinstance(value, Decimal):
        return value
    return Decimal(str(value))


def quantize_money(amount: Decimal, *, minor_unit: Decimal = CENT) -> Decimal:
    """Quantize currency to the given minor unit (default cents)."""
    return amount.quantize(minor_unit)


def quantize_shares(shares: Decimal, *, unit: Decimal = SHARE_6DP) -> Decimal:
    """Quantize share counts to 6 decimal places by default."""
    return shares.quantize(unit)


def safe_divide(numerator: Decimal, denominator: Decimal) -> Decimal:
    """Divide with guard against division by zero; returns 0 if denominator == 0."""
    if denominator == 0:
        return Decimal(0)
    return numerator / denominator

