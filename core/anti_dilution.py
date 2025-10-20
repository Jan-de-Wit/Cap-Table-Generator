from __future__ import annotations

from decimal import Decimal

from core.numeric import to_decimal


def full_ratchet(cp1: Decimal, pnew: Decimal) -> Decimal:
    """Full ratchet anti-dilution: new conversion price is min(CP1, Pnew)."""
    cp1_d = to_decimal(cp1)
    pnew_d = to_decimal(pnew)
    return cp1_d if cp1_d <= pnew_d else pnew_d


def weighted_average_broad_based(
    cp1: Decimal,
    outstanding_equity_equiv: Decimal,
    new_money: Decimal,
    pnew: Decimal,
) -> Decimal:
    """Broad-based weighted average anti-dilution.

    CP2 = CP1 * (A + (C/CP1)) / (A + (C/Pnew))
    where A=outstanding_equity_equiv, C=new_money
    """
    cp1_d = to_decimal(cp1)
    a = to_decimal(outstanding_equity_equiv)
    c = to_decimal(new_money)
    pnew_d = to_decimal(pnew)
    numerator = cp1_d * (a + (c / cp1_d))
    denominator = a + (c / pnew_d)
    return numerator / denominator if denominator != 0 else cp1_d

