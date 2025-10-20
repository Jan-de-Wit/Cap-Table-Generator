"""Excel formatting helpers."""

from __future__ import annotations

from typing import Any, Dict, Optional

import pandas as pd


def apply_number_format(
    worksheet: Any,
    row: int,
    col: int,
    value: Any,
    format_type: str = "general"
) -> None:
    """Apply number format to cell."""
    if format_type == "currency":
        # Format as currency with proper decimal places and commas
        worksheet.write(row, col, value, worksheet.workbook.add_format({"num_format": "$#,##0.00"}))
    elif format_type == "percent":
        # Format as percentage with proper decimal places
        worksheet.write(row, col, value, worksheet.workbook.add_format({"num_format": "0.00%"}))
    elif format_type == "integer":
        # Format as integer with commas for thousands separator
        worksheet.write(row, col, value, worksheet.workbook.add_format({"num_format": "#,##0"}))
    elif format_type == "shares":
        # Format shares as integers with commas (rounded to whole numbers)
        rounded_value = round(float(value)) if value is not None else 0
        worksheet.write(row, col, rounded_value, worksheet.workbook.add_format({"num_format": "#,##0"}))
    elif format_type == "decimal":
        worksheet.write(row, col, value, worksheet.workbook.add_format({"num_format": "#,##0.00"}))
    else:
        worksheet.write(row, col, value)


def create_formatted_cell(
    workbook: Any,
    format_type: str = "general"
) -> Any:
    """Create a formatted cell for writing values."""
    if format_type == "currency":
        return workbook.add_format({"num_format": "$#,##0.00"})
    elif format_type == "percent":
        return workbook.add_format({"num_format": "0.00%"})
    elif format_type == "integer":
        return workbook.add_format({"num_format": "#,##0"})
    elif format_type == "shares":
        return workbook.add_format({"num_format": "#,##0"})
    elif format_type == "decimal":
        return workbook.add_format({"num_format": "#,##0.00"})
    else:
        return workbook.add_format()


def write_formatted_value(
    worksheet: Any,
    row: int,
    col: int,
    value: Any,
    format_type: str = "general",
    workbook: Any = None
) -> None:
    """Write a value with proper formatting, rounding shares to integers."""
    if workbook is None:
        # Try to get workbook from worksheet if not provided
        workbook = getattr(worksheet, 'workbook', None)
        if workbook is None:
            # Fallback to basic write if no workbook available
            worksheet.write(row, col, value)
            return
    
    if format_type == "shares":
        # Round shares to integers
        rounded_value = round(float(value)) if value is not None else 0
        format_obj = workbook.add_format({"num_format": "#,##0"})
        worksheet.write(row, col, rounded_value, format_obj)
    elif format_type == "currency":
        format_obj = workbook.add_format({"num_format": "$#,##0.00"})
        worksheet.write(row, col, value, format_obj)
    elif format_type == "percent":
        format_obj = workbook.add_format({"num_format": "0.00%"})
        worksheet.write(row, col, value, format_obj)
    elif format_type == "integer":
        format_obj = workbook.add_format({"num_format": "#,##0"})
        worksheet.write(row, col, value, format_obj)
    elif format_type == "decimal":
        format_obj = workbook.add_format({"num_format": "#,##0.00"})
        worksheet.write(row, col, value, format_obj)
    else:
        worksheet.write(row, col, value)


def apply_conditional_formatting(
    worksheet: Any,
    range_ref: str,
    workbook: Any
) -> None:
    """Apply conditional formatting for OK/MISMATCH/CHECK status."""
    # OK - Green background
    worksheet.conditional_format(range_ref, {
        'type': 'text',
        'criteria': 'containing',
        'value': 'OK',
        'format': workbook.add_format({'bg_color': '#C6EFCE', 'font_color': '#006100'})
    })
    
    # MISMATCH - Red background
    worksheet.conditional_format(range_ref, {
        'type': 'text',
        'criteria': 'containing',
        'value': 'MISMATCH',
        'format': workbook.add_format({'bg_color': '#FFC7CE', 'font_color': '#9C0006'})
    })
    
    # CHECK - Yellow background
    worksheet.conditional_format(range_ref, {
        'type': 'text',
        'criteria': 'containing',
        'value': 'CHECK',
        'format': workbook.add_format({'bg_color': '#FFEB9C', 'font_color': '#9C5700'})
    })


def freeze_panes(worksheet: Any, freeze_row: int = 1, freeze_col: int = 0) -> None:
    """Freeze panes at specified row and column."""
    worksheet.freeze_panes(freeze_row, freeze_col)


def auto_fit_columns(worksheet: Any, start_col: int = 0, end_col: int = 10) -> None:
    """Auto-fit column widths."""
    for col in range(start_col, end_col + 1):
        worksheet.set_column(col, col, 15)  # Default width