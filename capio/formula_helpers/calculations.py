"""Excel calculation formula helpers with proper decimal precision."""

from __future__ import annotations

from decimal import Decimal
from typing import Optional


def share_calculation_formula(
    investment_amount_ref: str,
    price_per_share_ref: str,
    shares_issued_ref: str
) -> str:
    """Generate share calculation formula with fallback logic."""
    return f'=IF({shares_issued_ref} > 0, {shares_issued_ref}, IF({price_per_share_ref} > 0, ROUND({investment_amount_ref} / {price_per_share_ref}, 0), 0))'


def conversion_shares_formula(
    principal_ref: str,
    conversion_price_ref: str,
    accrued_interest_ref: str = "0"
) -> str:
    """Generate conversion shares formula with proper rounding."""
    return f"=ROUND(({principal_ref} + {accrued_interest_ref}) / {conversion_price_ref}, 0)"


def anti_dilution_formula(
    old_conversion_price_ref: str,
    new_issue_price_ref: str,
    pre_money_shares_ref: str,
    new_money_ref: str,
    anti_dilution_type: str = "broad_based_weighted_average"
) -> str:
    """Generate anti-dilution adjustment formula per Knowledge Base."""
    if anti_dilution_type == "full_ratchet":
        return f"=MIN({old_conversion_price_ref}, {new_issue_price_ref})"
    else:  # broad_based_weighted_average
        return f"=ROUND({old_conversion_price_ref} * ({pre_money_shares_ref} + ({new_money_ref} / {old_conversion_price_ref})) / ({pre_money_shares_ref} + ({new_money_ref} / {new_issue_price_ref})), 4)"


def ownership_percentage_formula(
    individual_shares_ref: str,
    total_shares_ref: str
) -> str:
    """Generate ownership percentage formula with division safety."""
    return f"=IF({total_shares_ref} > 0, ROUND({individual_shares_ref} / {total_shares_ref}, 6), 0)"


def vesting_formula(
    total_shares_ref: str,
    months_vested_ref: str,
    total_vesting_months_ref: str,
    cliff_months_ref: str = "0"
) -> str:
    """Generate time-based vesting formula."""
    return f"=ROUND(IF({months_vested_ref} < {cliff_months_ref}, 0, MIN(1, ({months_vested_ref} - {cliff_months_ref}) / ({total_vesting_months_ref} - {cliff_months_ref}))) * {total_shares_ref}, 0)"


def pro_rata_formula(
    holder_ownership_ref: str,
    new_round_shares_ref: str,
    pro_rata_percentage_ref: Optional[str] = None
) -> str:
    """Generate pro-rata allocation formula."""
    if pro_rata_percentage_ref:
        return f"=ROUND(MIN({pro_rata_percentage_ref}, {holder_ownership_ref} * {new_round_shares_ref}), 0)"
    else:
        return f"=ROUND({holder_ownership_ref} * {new_round_shares_ref}, 0)"


def liquidation_preference_formula(
    shares_ref: str,
    preference_multiple_ref: str,
    participating_ref: str,
    cap_multiple_ref: str = "NULL",
    ownership_pct_ref: str = "0",
    total_proceeds_ref: str = "0"
) -> str:
    """Generate liquidation preference formula with participation logic."""
    # Non-participating: MAX(preference, as-converted)
    # Participating: preference + pro-rata share until cap
    return f"""=IF({participating_ref} = "Yes", 
        MIN({shares_ref} * {preference_multiple_ref}, {cap_multiple_ref} * {shares_ref}) + 
        ({ownership_pct_ref} * MAX(0, {total_proceeds_ref} - SUM(tbl_PreferenceStack[Liquidation Preference]))),
        MAX({shares_ref} * {preference_multiple_ref}, {ownership_pct_ref} * {total_proceeds_ref}))"""


def option_pool_solver_formula(
    target_pct_ref: str,
    common_shares_ref: str,
    preferred_shares_ref: str,
    convertible_shares_ref: str
) -> str:
    """Generate option pool solver formula."""
    # Solve: NewPool = %T * (Common + Pref + Convertibles + NewPool)
    # Rearranged: NewPool = (%T * (Common + Pref + Convertibles)) / (1 - %T)
    return f"=ROUND(({target_pct_ref} * ({common_shares_ref} + {preferred_shares_ref} + {convertible_shares_ref})) / (1 - {target_pct_ref}), 0)"


def safe_conversion_price_formula(
    cap_ref: str,
    discount_ref: str,
    round_price_ref: str,
    pre_money_shares_ref: str,
    is_post_money_ref: str = "FALSE"
) -> str:
    """Generate SAFE conversion price formula."""
    # Pre-money: MIN(cap/pre_money_shares, round_price * (1-discount))
    # Post-money: round_price
    return f"""=IF({is_post_money_ref} = "TRUE", 
        {round_price_ref}, 
        MIN({cap_ref} / {pre_money_shares_ref}, {round_price_ref} * (1 - {discount_ref})))"""


def note_conversion_price_formula(
    cap_ref: str,
    discount_ref: str,
    round_price_ref: str,
    pre_money_shares_ref: str
) -> str:
    """Generate convertible note conversion price formula."""
    return f"=MIN({cap_ref} / {pre_money_shares_ref}, {round_price_ref} * (1 - {discount_ref}))"
