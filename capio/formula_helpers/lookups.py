"""Excel lookup formula helpers."""

from __future__ import annotations

from typing import List, Optional


def xlookup_formula(
    lookup_value: str,
    lookup_array: str,
    return_array: str,
    if_not_found: str = '""',
    match_mode: int = 0,
    search_mode: int = 1
) -> str:
    """Generate XLOOKUP formula with fallback to INDEX/MATCH."""
    # Use XLOOKUP if available (Excel 365+), fallback to INDEX/MATCH
    return f'=IFERROR(XLOOKUP({lookup_value}, {lookup_array}, {return_array}, {if_not_found}, {match_mode}, {search_mode}), INDEX({return_array}, MATCH({lookup_value}, {lookup_array}, 0)))'


def cross_sheet_xlookup_formula(
    sheet_name: str,
    lookup_value: str,
    lookup_array: str,
    return_array: str,
    if_not_found: str = '""',
    match_mode: int = 0,
    search_mode: int = 1
) -> str:
    """Generate cross-sheet XLOOKUP formula."""
    lookup_ref = f"{sheet_name}!{lookup_array}"
    return_ref = f"{sheet_name}!{return_array}"
    return f'=IFERROR(XLOOKUP({lookup_value}, {lookup_ref}, {return_ref}, {if_not_found}, {match_mode}, {search_mode}), INDEX({return_ref}, MATCH({lookup_value}, {lookup_ref}, 0)))'


def sumifs_formula(
    sum_range: str,
    criteria_ranges: List[str],
    criteria_values: List[str]
) -> str:
    """Generate SUMIFS formula with multiple criteria."""
    if len(criteria_ranges) != len(criteria_values):
        raise ValueError("criteria_ranges and criteria_values must have same length")
    
    criteria_pairs = []
    for range_ref, value in zip(criteria_ranges, criteria_values):
        criteria_pairs.append(f"{range_ref}, {value}")
    
    criteria_string = ", ".join(criteria_pairs)
    return f"=SUMIFS({sum_range}, {criteria_string})"


def cross_sheet_sumifs_formula(
    sheet_name: str,
    sum_range: str,
    criteria_ranges: List[str],
    criteria_values: List[str]
) -> str:
    """Generate cross-sheet SUMIFS formula."""
    if len(criteria_ranges) != len(criteria_values):
        raise ValueError("criteria_ranges and criteria_values must have same length")
    
    # Add sheet reference to sum_range
    full_sum_range = f"{sheet_name}!{sum_range}"
    
    criteria_pairs = []
    for range_ref, value in zip(criteria_ranges, criteria_values):
        full_range_ref = f"{sheet_name}!{range_ref}"
        criteria_pairs.append(f"{full_range_ref}, {value}")
    
    criteria_string = ", ".join(criteria_pairs)
    return f"=SUMIFS({full_sum_range}, {criteria_string})"


def table_reference(table_name: str, column_name: str, criteria: Optional[str] = None) -> str:
    """Generate structured table reference."""
    if criteria:
        return f"=SUMIFS({table_name}[{column_name}], {criteria})"
    else:
        return f"={table_name}[{column_name}]"


def cross_sheet_table_reference(
    sheet_name: str,
    table_name: str,
    column_name: str,
    criteria: Optional[str] = None
) -> str:
    """Generate cross-sheet structured table reference."""
    if criteria:
        return f"=SUMIFS({sheet_name}!{table_name}[{column_name}], {sheet_name}!{criteria})"
    else:
        return f"={sheet_name}!{table_name}[{column_name}]"


def named_range_ref(range_name: str) -> str:
    """Generate named range reference."""
    return f"={range_name}"


def cross_sheet_named_range_ref(sheet_name: str, range_name: str) -> str:
    """Generate cross-sheet named range reference."""
    return f"={sheet_name}!{range_name}"


def get_round_parameter_formula(
    round_name: str,
    parameter_name: str,
    sheet_name: str = "Data"
) -> str:
    """Generate formula to get round parameter from Data sheet."""
    return cross_sheet_xlookup_formula(
        sheet_name,
        f'"{round_name}"',
        f"tbl_Rounds[RoundName]",
        f"tbl_Rounds[{parameter_name}]",
        "0"
    )


def get_holder_shares_formula(
    holder_name: str,
    round_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to get holder shares from Holdings sheet."""
    return cross_sheet_sumifs_formula(
        sheet_name,
        "tbl_Issuances[NewShares]",
        ["tbl_Issuances[HolderName]", "tbl_Issuances[Round]"],
        [f'"{holder_name}"', f'"{round_name}"']
    )


def get_holder_investment_formula(
    holder_name: str,
    round_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to get holder investment amount from Holdings sheet."""
    return cross_sheet_sumifs_formula(
        sheet_name,
        "tbl_Issuances[InvestmentAmount]",
        ["tbl_Issuances[HolderName]", "tbl_Issuances[Round]"],
        [f'"{holder_name}"', f'"{round_name}"']
    )


def get_conversion_shares_formula(
    holder_name: str,
    round_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to get conversion shares from Holdings sheet."""
    return cross_sheet_sumifs_formula(
        sheet_name,
        "tbl_Conversions[SharesConverted]",
        ["tbl_Conversions[HolderName]", "tbl_Conversions[Round]"],
        [f'"{holder_name}"', f'"{round_name}"']
    )


def get_exercise_shares_formula(
    holder_name: str,
    round_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to get exercise shares from Holdings sheet."""
    return cross_sheet_sumifs_formula(
        sheet_name,
        "tbl_Exercises[SharesExercised]",
        ["tbl_Exercises[HolderName]", "tbl_Exercises[Round]"],
        [f'"{holder_name}"', f'"{round_name}"']
    )


def get_total_outstanding_convertibles_formula(
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to get total outstanding convertibles from Holdings sheet."""
    return f"=SUM({sheet_name}!tbl_Notes[Principal]) + SUM({sheet_name}!tbl_SAFEs[Amount])"


def get_round_total_shares_formula(
    round_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to get total shares for a round from Holdings sheet."""
    return cross_sheet_sumifs_formula(
        sheet_name,
        "tbl_Issuances[NewShares]",
        ["tbl_Issuances[Round]"],
        [f'"{round_name}"']
    )


def get_round_total_investment_formula(
    round_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to get total investment for a round from Holdings sheet."""
    return cross_sheet_sumifs_formula(
        sheet_name,
        "tbl_Issuances[InvestmentAmount]",
        ["tbl_Issuances[Round]"],
        [f'"{round_name}"']
    )


def get_holder_total_shares_formula(
    holder_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula for total shares held by a specific holder across all rounds."""
    return f"=SUMIFS({sheet_name}!tbl_Issuances[NewShares], {sheet_name}!tbl_Issuances[HolderName], \"{holder_name}\") + SUMIFS({sheet_name}!tbl_Conversions[SharesConverted], {sheet_name}!tbl_Conversions[HolderName], \"{holder_name}\") + SUMIFS({sheet_name}!tbl_Exercises[SharesExercised], {sheet_name}!tbl_Exercises[HolderName], \"{holder_name}\")"


def get_holder_total_investment_formula(
    holder_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula for total investment by a specific holder across all rounds."""
    return f"=SUMIFS({sheet_name}!tbl_Issuances[InvestmentAmount], {sheet_name}!tbl_Issuances[HolderName], \"{holder_name}\")"


def get_ownership_percentage_formula(
    holder_shares_cell: str,
    total_shares_cell: str
) -> str:
    """Generate formula for ownership percentage."""
    return f"=IF({total_shares_cell} > 0, {holder_shares_cell} / {total_shares_cell}, 0)"


def get_current_valuation_formula(
    shares_cell: str,
    current_price_cell: str
) -> str:
    """Generate formula for current valuation."""
    return f"={shares_cell} * {current_price_cell}"


def get_vested_shares_formula(
    total_shares_cell: str,
    vesting_percentage_cell: str
) -> str:
    """Generate formula for vested shares."""
    return f"={total_shares_cell} * {vesting_percentage_cell}"


def get_unvested_shares_formula(
    total_shares_cell: str,
    vested_shares_cell: str
) -> str:
    """Generate formula for unvested shares."""
    return f"={total_shares_cell} - {vested_shares_cell}"


def get_conversion_status_formula(
    holder_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to check if holder has converted instruments."""
    conversion_formula = cross_sheet_sumifs_formula(
        sheet_name,
        "tbl_Conversions[SharesConverted]",
        ["tbl_Conversions[HolderName]"],
        [f'"{holder_name}"']
    )
    return f'=IF({conversion_formula[1:]} > 0, "Converted", "Outstanding")'


def get_exercise_status_formula(
    holder_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to check if holder has exercised options/warrants."""
    exercise_formula = cross_sheet_sumifs_formula(
        sheet_name,
        "tbl_Exercises[SharesExercised]",
        ["tbl_Exercises[HolderName]"],
        [f'"{holder_name}"']
    )
    return f'=IF({exercise_formula[1:]} > 0, "Exercised", "Unexercised")'


def get_total_outstanding_shares_formula(sheet_name: str = "Holdings") -> str:
    """Generate formula for total outstanding shares across all rounds."""
    return f"=SUM({sheet_name}!tbl_Issuances[NewShares]) + SUM({sheet_name}!tbl_Conversions[SharesConverted]) + SUM({sheet_name}!tbl_Exercises[SharesExercised])"


def get_total_investment_formula(sheet_name: str = "Holdings") -> str:
    """Generate formula for total investment across all rounds."""
    return f"=SUM({sheet_name}!tbl_Issuances[InvestmentAmount])"


def get_round_count_formula(sheet_name: str = "Holdings") -> str:
    """Generate formula for number of rounds."""
    return f"=COUNTA(UNIQUE({sheet_name}!tbl_Issuances[Round]))"


def get_holder_count_formula(sheet_name: str = "Holdings") -> str:
    """Generate formula for number of unique holders."""
    return f"=COUNTA(UNIQUE({sheet_name}!tbl_Issuances[HolderName]))"


def get_event_count_formula(event_type: str, sheet_name: str = "Transactions") -> str:
    """Generate formula for count of specific event type."""
    return f"=COUNTIFS({sheet_name}!tbl_Transactions_All[Event Type], \"{event_type}\")"


def get_average_investment_formula(sheet_name: str = "Holdings") -> str:
    """Generate formula for average investment per round."""
    return f"=AVERAGE({sheet_name}!tbl_Issuances[InvestmentAmount])"


def get_median_investment_formula(sheet_name: str = "Holdings") -> str:
    """Generate formula for median investment per round."""
    return f"=MEDIAN({sheet_name}!tbl_Issuances[InvestmentAmount])"


def get_max_investment_formula(sheet_name: str = "Holdings") -> str:
    """Generate formula for maximum investment in a single round."""
    return f"=MAX({sheet_name}!tbl_Issuances[InvestmentAmount])"


def get_min_investment_formula(sheet_name: str = "Holdings") -> str:
    """Generate formula for minimum investment in a single round."""
    return f"=MIN({sheet_name}!tbl_Issuances[InvestmentAmount])"


def get_round_by_round_investment_formula(
    round_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula for investment in a specific round."""
    return f"=SUMIFS({sheet_name}!tbl_Issuances[InvestmentAmount], {sheet_name}!tbl_Issuances[Round], \"{round_name}\")"


def get_round_by_round_shares_formula(
    round_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula for shares issued in a specific round."""
    return f"=SUMIFS({sheet_name}!tbl_Issuances[NewShares], {sheet_name}!tbl_Issuances[Round], \"{round_name}\")"


def get_price_per_share_formula(
    round_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula for price per share in a specific round."""
    return f"=AVERAGEIFS({sheet_name}!tbl_Issuances[PricePerShare], {sheet_name}!tbl_Issuances[Round], \"{round_name}\")"


def get_round_valuation_formula(
    round_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula for round valuation (total investment / ownership percentage)."""
    investment_formula = get_round_total_investment_formula(round_name, sheet_name)
    shares_formula = get_round_total_shares_formula(round_name, sheet_name)
    total_shares_formula = get_total_outstanding_shares_formula(sheet_name)
    return f"=IF({shares_formula[1:]} > 0, {investment_formula[1:]} / ({shares_formula[1:]} / {total_shares_formula[1:]}), 0)"


def get_dilution_percentage_formula(
    round_name: str,
    previous_round_name: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula for dilution percentage between rounds."""
    current_shares = get_round_total_shares_formula(round_name, sheet_name)
    previous_shares = get_round_total_shares_formula(previous_round_name, sheet_name)
    return f"=IF({previous_shares[1:]} > 0, ({current_shares[1:]} - {previous_shares[1:]}) / {previous_shares[1:]}, 0)"


def get_anti_dilution_adjustment_formula(
    original_price_cell: str,
    new_price_cell: str,
    shares_cell: str
) -> str:
    """Generate formula for anti-dilution adjustment."""
    return f"=IF({new_price_cell} < {original_price_cell}, {shares_cell} * ({original_price_cell} / {new_price_cell}), {shares_cell})"


def get_pro_rata_allocation_formula(
    holder_investment_cell: str,
    total_investment_cell: str,
    available_shares_cell: str
) -> str:
    """Generate formula for pro rata allocation."""
    return f"=IF({total_investment_cell} > 0, {holder_investment_cell} / {total_investment_cell} * {available_shares_cell}, 0)"


def get_fully_diluted_shares_formula(sheet_name: str = "Holdings") -> str:
    """Generate formula for fully diluted shares (including options, warrants, convertibles)."""
    return f"={get_total_outstanding_shares_formula(sheet_name)[1:]} + SUM({sheet_name}!tbl_Options[TotalShares]) + SUM({sheet_name}!tbl_Warrants[WarrantShares])"


def get_fully_diluted_ownership_formula(
    holder_shares_cell: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula for fully diluted ownership percentage."""
    fd_shares = get_fully_diluted_shares_formula(sheet_name)
    return f"=IF({fd_shares[1:]} > 0, {holder_shares_cell} / {fd_shares[1:]}, 0)"


def get_round_parameter_formula_cell(
    round_cell: str,
    parameter_name: str,
    sheet_name: str = "Parameters"
) -> str:
    """Generate formula to lookup round parameter from Parameters sheet using cell reference."""
    return cross_sheet_xlookup_formula(
        sheet_name,
        round_cell,
        "tbl_RoundParameters[Round]",
        f"tbl_RoundParameters[{parameter_name}]"
    )


def get_holder_shares_formula_cell(
    holder_cell: str,
    round_cell: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to get holder shares from Holdings sheet using cell references."""
    return cross_sheet_sumifs_formula(
        sheet_name,
        "tbl_Issuances[NewShares]",
        ["tbl_Issuances[HolderName]", "tbl_Issuances[Round]"],
        [holder_cell, round_cell]
    )


def get_conversion_shares_formula_cell(
    holder_cell: str,
    round_cell: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to get conversion shares from Holdings sheet using cell references."""
    return cross_sheet_sumifs_formula(
        sheet_name,
        "tbl_Conversions[SharesConverted]",
        ["tbl_Conversions[HolderName]", "tbl_Conversions[Round]"],
        [holder_cell, round_cell]
    )


def get_exercise_shares_formula_cell(
    holder_cell: str,
    round_cell: str,
    sheet_name: str = "Holdings"
) -> str:
    """Generate formula to get exercise shares from Holdings sheet using cell references."""
    return cross_sheet_sumifs_formula(
        sheet_name,
        "tbl_Exercises[SharesExercised]",
        ["tbl_Exercises[HolderName]", "tbl_Exercises[Round]"],
        [holder_cell, round_cell]
    )
