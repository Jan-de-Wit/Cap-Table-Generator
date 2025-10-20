"""Excel calculation formula helpers."""

from __future__ import annotations

from typing import Optional


def share_calculation_formula(
    investment_amount_ref: str,
    price_per_share_ref: str,
    shares_issued_ref: str
) -> str:
    """Generate share calculation formula with fallback logic."""
    return f'=IF({shares_issued_ref} > 0, {shares_issued_ref}, IF({price_per_share_ref} > 0, {investment_amount_ref} / {price_per_share_ref}, 0))'


def conversion_shares_formula(
    principal_ref: str,
    conversion_price_ref: str,
    accrued_interest_ref: str = "0"
) -> str:
    """Generate conversion shares formula."""
    return f"=({principal_ref} + {accrued_interest_ref}) / {conversion_price_ref}"


def anti_dilution_formula(
    old_conversion_price_ref: str,
    new_issue_price_ref: str,
    pre_money_shares_ref: str,
    new_money_ref: str,
    anti_dilution_type: str = "broad_based_weighted_average"
) -> str:
    """Generate anti-dilution adjustment formula."""
    if anti_dilution_type == "full_ratchet":
        return f"=MIN({old_conversion_price_ref}, {new_issue_price_ref})"
    else:  # broad_based_weighted_average
        return f"={old_conversion_price_ref} * ({pre_money_shares_ref} + ({new_money_ref} / {old_conversion_price_ref})) / ({pre_money_shares_ref} + ({new_money_ref} / {new_issue_price_ref}))"


def ownership_percentage_formula(
    individual_shares_ref: str,
    total_shares_ref: str
) -> str:
    """Generate ownership percentage formula with division safety."""
    return f"=IF({total_shares_ref} > 0, {individual_shares_ref} / {total_shares_ref}, 0)"


def vesting_formula(
    total_shares_ref: str,
    months_vested_ref: str,
    total_vesting_months_ref: str,
    cliff_months_ref: str = "0"
) -> str:
    """Generate time-based vesting formula."""
    return f"=IF({months_vested_ref} < {cliff_months_ref}, 0, MIN(1, ({months_vested_ref} - {cliff_months_ref}) / ({total_vesting_months_ref} - {cliff_months_ref}))) * {total_shares_ref}"


def pro_rata_formula(
    holder_ownership_ref: str,
    new_round_shares_ref: str,
    pro_rata_percentage_ref: Optional[str] = None
) -> str:
    """Generate pro-rata allocation formula."""
    if pro_rata_percentage_ref:
        return f"=MIN({pro_rata_percentage_ref}, {holder_ownership_ref} * {new_round_shares_ref})"
    else:
        return f"={holder_ownership_ref} * {new_round_shares_ref}"
