from __future__ import annotations

from decimal import Decimal

from core.numeric import to_decimal


def compute_safe_conversion_price(
    pm_post_money: Decimal | None,
    round_price: Decimal | None,
    discount: Decimal | None,
    cap: Decimal | None,
) -> Decimal:
    """Compute SAFE conversion price using cap and/or discount rules (basic).

    Returns the better (lower) of cap-implied CP and discount-implied CP, if present.
    """
    candidates: list[Decimal] = []
    if cap and pm_post_money and pm_post_money > 0:
        # CP_cap = Cap / PostMoney
        candidates.append(to_decimal(cap) / to_decimal(pm_post_money))
    if discount and round_price:
        # CP_disc = RoundPrice * (1 - discount)
        candidates.append(to_decimal(round_price) * (Decimal(1) - to_decimal(discount)))
    if not candidates:
        if round_price:
            return to_decimal(round_price)
        raise ValueError("Insufficient inputs to compute SAFE conversion price")
    return min(candidates)

