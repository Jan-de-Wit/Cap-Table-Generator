"""Base sheet builder class with common functionality."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

import pandas as pd


class BaseSheetBuilder(ABC):
    """Base class for building Excel sheets."""
    
    def __init__(self, workbook: Any, excel_writer: pd.ExcelWriter):
        """Initialize sheet builder with workbook and writer."""
        self.workbook = workbook
        self.excel_writer = excel_writer
        self.current_row = 0
    
    @abstractmethod
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create the sheet with given data."""
        pass
    
    def get_next_row(self) -> int:
        """Get next available row and increment counter."""
        row = self.current_row
        self.current_row += 1
        return row
    
    def write_header(
        self,
        worksheet: Any,
        text: str,
        row: Optional[int] = None,
        col: int = 0,
        bold: bool = True
    ) -> None:
        """Write header text with optional formatting."""
        if row is None:
            row = self.get_next_row()
        
        if bold:
            worksheet.write(row, col, text, self.workbook.add_format({"bold": True}))
        else:
            worksheet.write(row, col, text)
    
    def add_spacer(self, worksheet: Any, rows: int = 1) -> None:
        """Add spacer rows."""
        for _ in range(rows):
            self.get_next_row()
    
    def write_table(
        self,
        worksheet: Any,
        df: pd.DataFrame,
        start_row: Optional[int] = None,
        start_col: int = 0,
        table_name: Optional[str] = None,
        column_formats: Optional[Dict[str, str]] = None
    ) -> None:
        """Write DataFrame as Excel table with optional column formatting."""
        if start_row is None:
            start_row = self.current_row
        
        # Ensure unique table name
        if table_name is None:
            table_name = f"tbl_{worksheet.name}_{start_row}_{start_col}"
        
        # Write data with formatting if specified
        if column_formats:
            self._write_formatted_table(worksheet, df, start_row, start_col, column_formats)
        else:
            # Write data first
            df.to_excel(
                self.excel_writer,
                sheet_name=worksheet.name,
                index=False,
                startrow=start_row,
                header=True
            )
        
        # Create table only if there's at least one row of data
        nrows, ncols = df.shape
        if nrows > 0:
            headers = [{"header": c} for c in df.columns]
            worksheet.add_table(
                start_row, start_col, start_row + nrows, start_col + ncols - 1,
                {"name": table_name, "columns": headers}
            )
        else:
            # Create empty table structure for formulas to reference
            headers = [{"header": c} for c in df.columns]
            worksheet.add_table(
                start_row, start_col, start_row + 1, start_col + len(df.columns) - 1,
                {"name": table_name, "columns": headers}
            )
        
        # Update current row (header + data rows + 1 spacer)
        self.current_row = start_row + nrows + 2
    
    def _write_formatted_table(
        self,
        worksheet: Any,
        df: pd.DataFrame,
        start_row: int,
        start_col: int,
        column_formats: Dict[str, str]
    ) -> None:
        """Write DataFrame with custom formatting per column."""
        from capio.formula_helpers.formatters import write_formatted_value
        
        # Write headers
        header_format = self.workbook.add_format({"bold": True, "bg_color": "#D0D0D0"})
        for col_idx, col_name in enumerate(df.columns):
            worksheet.write(start_row, start_col + col_idx, col_name, header_format)
        
        # Write data with formatting
        for row_idx, (_, row_data) in enumerate(df.iterrows()):
            for col_idx, (col_name, value) in enumerate(row_data.items()):
                format_type = column_formats.get(col_name, "general")
                write_formatted_value(
                    worksheet,
                    start_row + 1 + row_idx,
                    start_col + col_idx,
                    value,
                    format_type,
                    self.workbook
                )
    
    def add_formulas(
        self,
        worksheet: Any,
        formulas: List[Dict[str, Any]]
    ) -> None:
        """Add formulas to worksheet."""
        for formula_data in formulas:
            row = formula_data.get("row", self.get_next_row())
            col = formula_data.get("col", 0)
            formula = formula_data.get("formula", "")
            format_type = formula_data.get("format", "general")
            
            if formula:
                worksheet.write_formula(row, col, formula)
            else:
                value = formula_data.get("value", "")
                if format_type != "general":
                    from capio.formula_helpers.formatters import apply_number_format
                    apply_number_format(worksheet, row, col, value, format_type)
                else:
                    worksheet.write(row, col, value)
    
    def create_section(
        self,
        worksheet: Any,
        title: str,
        data: List[Dict[str, Any]],
        columns: List[str],
        table_name: Optional[str] = None,
        column_formats: Optional[Dict[str, str]] = None
    ) -> None:
        """Create a section with title and data table."""
        # Write section title
        self.write_header(worksheet, title)
        
        # Create DataFrame and table
        if data:
            df = pd.DataFrame(data)
            df = df[columns] if columns else df
            self.write_table(worksheet, df, table_name=table_name, column_formats=column_formats)
        else:
            # Create empty table structure
            empty_df = pd.DataFrame(columns=columns)
            self.write_table(worksheet, empty_df, table_name=table_name, column_formats=column_formats)
        
        # Add spacer
        self.add_spacer(worksheet)