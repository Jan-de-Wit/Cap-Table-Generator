from __future__ import annotations

from decimal import Decimal

from core.numeric import safe_divide
from core.numeric import to_decimal


def pro_rata_allocate(demands: dict[str, Decimal], available: Decimal) -> dict[str, Decimal]:
    """Allocate available amount proportionally to demands (by weight = demand).

    Returns allocations per holder id.
    """
    total_demand = sum((to_decimal(v) for v in demands.values()), start=Decimal(0))
    if total_demand == 0:
        return {k: Decimal(0) for k in demands}
    scale = safe_divide(to_decimal(available), total_demand)
    return {k: to_decimal(v) * scale for k, v in demands.items()}

