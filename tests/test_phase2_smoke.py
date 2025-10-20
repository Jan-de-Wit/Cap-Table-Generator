from __future__ import annotations

from decimal import Decimal

from core.allocators import pro_rata_allocate
from core.anti_dilution import full_ratchet
from core.anti_dilution import weighted_average_broad_based
from core.convertibles import compute_safe_conversion_price
from core.pool_solver import solve_post_money_pool
from core.rounding import round_money
from core.rounding import round_shares
from core.waterfall import WaterfallTranche
from core.waterfall import compute_simple_waterfall


def test_full_ratchet() -> None:
    assert full_ratchet(Decimal("2.00"), Decimal("1.50")) == Decimal("1.50")
    assert full_ratchet(Decimal("1.00"), Decimal("1.50")) == Decimal("1.00")


def test_wa_broad_based() -> None:
    cp2 = weighted_average_broad_based(
        cp1=Decimal("2.00"),
        outstanding_equity_equiv=Decimal("1000000"),
        new_money=Decimal("1000000"),
        pnew=Decimal("1.50"),
    )
    assert cp2 < Decimal("2.00")


def test_safe_cp() -> None:
    cp = compute_safe_conversion_price(
        pm_post_money=Decimal("10000000"),
        round_price=Decimal("2.00"),
        discount=Decimal("0.2"),
        cap=Decimal("8000000"),
    )
    # cap implies 0.8, discount implies 1.6 -> choose 0.8
    assert cp == Decimal("0.8")


def test_pro_rata_allocator() -> None:
    alloc = pro_rata_allocate({"A": Decimal("60"), "B": Decimal("40")}, available=Decimal("100"))
    assert round_money(alloc["A"]) == Decimal("60.000000")
    assert round_money(alloc["B"]) == Decimal("40.000000")


def test_pool_solver() -> None:
    # target 10% of post-money
    x = solve_post_money_pool(
        total_post_money_shares=Decimal("900"),
        target_pool_pct=Decimal("0.1"),
    )
    # x = (0.1 * 900) / (0.9) = 100
    assert round_shares(x) == Decimal("100.000000")


def test_waterfall() -> None:
    tranches = [
        WaterfallTranche(name="Debt", amount=Decimal("50")),
        WaterfallTranche(name="Pref", amount=Decimal("100")),
        WaterfallTranche(name="Common", amount=Decimal("999999")),
    ]
    allocs = compute_simple_waterfall(tranches, proceeds=Decimal("120"))
    assert allocs == [Decimal("50"), Decimal("70"), Decimal("0")]

