"""Excel validation formula helpers."""

from __future__ import annotations


def parity_check_formula(
    python_value_ref: str,
    excel_formula_ref: str,
    tolerance: float = 1e-9
) -> str:
    """Generate parity check formula comparing Python value vs Excel formula."""
    return f'=IF(ABS({python_value_ref} - {excel_formula_ref}) < {tolerance}, "OK", "MISMATCH")'


def sum_validation_formula(
    sum_range: str,
    expected_total_ref: str,
    tolerance: float = 1e-9
) -> str:
    """Generate sum validation formula."""
    return f'=IF(ABS(SUM({sum_range}) - {expected_total_ref}) < {tolerance}, "OK", "MISMATCH")'


def consistency_check_formula(
    value1_ref: str,
    value2_ref: str,
    description: str = "Consistency",
    tolerance: float = 1e-9
) -> str:
    """Generate consistency check formula."""
    return f'=IF(ABS({value1_ref} - {value2_ref}) < {tolerance}, "OK", "CHECK")'
