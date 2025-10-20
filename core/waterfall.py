from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class WaterfallTranche:
    name: str
    amount: Decimal


def compute_simple_waterfall(
    tranches: Sequence[WaterfallTranche],
    proceeds: Decimal,
) -> list[Decimal]:
    """Allocate proceeds across ordered tranches (debt -> prefs -> common).

    Phase 2 skeleton: waterfall stops when proceeds exhausted.
    Returns allocations per tranche in order.
    """
    remaining = proceeds
    allocations: list[Decimal] = []
    for t in tranches:
        alloc = min(t.amount, remaining)
        allocations.append(alloc)
        remaining -= alloc
        if remaining <= 0:
            remaining = Decimal(0)
    return allocations

