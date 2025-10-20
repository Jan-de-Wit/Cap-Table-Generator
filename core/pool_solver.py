from __future__ import annotations

from decimal import Decimal

from core.numeric import to_decimal


def solve_post_money_pool(total_post_money_shares: Decimal, target_pool_pct: Decimal) -> Decimal:
    """Compute new options to add so that pool is target % of post-money.

    x = options_to_add, T = existing post-money shares before adding x, p = target pct
    Solve: x / (T + x) = p  =>  x = (p * T) / (1 - p)
    """
    p = to_decimal(target_pool_pct)
    t = to_decimal(total_post_money_shares)
    if p >= 1:
        raise ValueError("target_pool_pct must be < 1")
    return (p * t) / (Decimal(1) - p)

