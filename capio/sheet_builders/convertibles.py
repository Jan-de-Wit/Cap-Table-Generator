"""Convertibles sheet builder for tracking convertible instruments."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from .base import BaseSheetBuilder


class ConvertiblesBuilder(BaseSheetBuilder):
    """Build Convertibles sheet for tracking convertible instruments."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Convertibles sheet."""
        worksheet = self.workbook.add_worksheet("Convertibles")
        
        # Header
        self.write_header(worksheet, "Convertible Instruments Tracking", bold=True)
        self.add_spacer(worksheet)
        
        # Create convertible sections
        self._create_notes_section(worksheet, data, include_formulas)
        self._create_safes_section(worksheet, data, include_formulas)
        self._create_conversions_section(worksheet, data, include_formulas)
        self._add_conversion_preview(worksheet, data, include_formulas)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _create_notes_section(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create convertible notes section."""
        notes_data = []
        for note in data.get("notes", []):
            notes_data.append({
                "Holder": note.get("holder", ""),
                "Principal": note.get("principal", 0),
                "Interest Rate": note.get("interest", 0),
                "Maturity Date": note.get("maturity_date", ""),
                "Cap": note.get("cap", 0),
                "Discount": note.get("discount", 0),
                "Conversion Triggers": ", ".join(note.get("conversion_triggers", [])),
                "Status": "Outstanding"  # Will be updated with formula if needed
            })
        
        # Create the table first
        start_row = self.current_row
        self.create_section(
            worksheet,
            "Convertible Notes",
            notes_data,
            ["Holder", "Principal", "Interest Rate", "Maturity Date", "Cap", "Discount", "Conversion Triggers", "Status"],
            table_name="tbl_ConvertiblesNotes",  # Different name to avoid conflict with Data sheet
            column_formats={
                "Principal": "currency",
                "Interest Rate": "percent",
                "Cap": "currency",
                "Discount": "percent"
            }
        )
        
        # Add formulas after table creation
        if include_formulas:
            self._add_notes_formulas(worksheet, start_row, len(notes_data))
    
    def _add_notes_formulas(self, worksheet: Any, start_row: int, num_rows: int) -> None:
        """Add formulas to notes table."""
        for i in range(num_rows):
            row = start_row + 2 + i  # +2 for section title and header row
            
            # Status formula: Check if converted
            worksheet.write_formula(row - 1, 7, f'=IFERROR(SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Holder], A{row}, tbl_Issuances[IssuanceType], "CONVERSION"), "Outstanding")')
    
    def _create_safes_section(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create SAFEs section."""
        safes_data = []
        for safe in data.get("safes", []):
            safes_data.append({
                "Holder": safe.get("holder", ""),
                "Amount": safe.get("amount", 0),
                "Cap": safe.get("cap", 0),
                "Discount": safe.get("discount", 0),
                "Is MFN": safe.get("is_mfn", False),
                "Is Post Money": safe.get("is_post_money", False),
                "Conversion Triggers": ", ".join(safe.get("conversion_triggers", [])),
                "Status": "Outstanding"  # Will be updated with formula if needed
            })
        
        # Create the table first
        start_row = self.current_row
        self.create_section(
            worksheet,
            "SAFEs",
            safes_data,
            ["Holder", "Amount", "Cap", "Discount", "Is MFN", "Is Post Money", "Conversion Triggers", "Status"],
            table_name="tbl_ConvertiblesSAFEs",  # Different name to avoid conflict with Data sheet
            column_formats={
                "Amount": "currency",
                "Cap": "currency",
                "Discount": "percent"
            }
        )
        
        # Add formulas after table creation
        if include_formulas:
            self._add_safes_formulas(worksheet, start_row, len(safes_data))
    
    def _add_safes_formulas(self, worksheet: Any, start_row: int, num_rows: int) -> None:
        """Add formulas to SAFEs table."""
        for i in range(num_rows):
            row = start_row + 2 + i  # +2 for section title and header row
            
            # Status formula: Check if converted
            worksheet.write_formula(row - 1, 7, f'=IFERROR(SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Holder], A{row}, tbl_Issuances[IssuanceType], "CONVERSION"), "Outstanding")')
    
    def _create_conversions_section(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create conversions section."""
        conversions_data = []
        for conversion in data.get("conversions", []):
            conversions_data.append({
                "Holder": conversion.get("holder", ""),
                "From Security": conversion.get("security_class_from", ""),
                "To Security": conversion.get("security_class_to", ""),
                "Conversion Price": conversion.get("conversion_price", 0),
                "Conversion Ratio": conversion.get("conversion_ratio", 1.0),
                "Accrued Interest": conversion.get("accrued_interest", 0),
                "Conversion Triggers": ", ".join(conversion.get("conversion_triggers", []))
            })
        
        self.create_section(
            worksheet,
            "Conversions",
            conversions_data,
            ["Holder", "From Security", "To Security", "Conversion Price", "Conversion Ratio", "Accrued Interest", "Conversion Triggers"],
            table_name="tbl_ConvertiblesConversions",  # Different name to avoid conflict with Data sheet
            column_formats={
                "Conversion Price": "currency",
                "Conversion Ratio": "decimal",
                "Accrued Interest": "currency"
            }
        )
    
    def _add_conversion_preview(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Add conversion preview calculations."""
        if include_formulas:
            # Add conversion preview formulas
            preview_data = [
                {
                    "Instrument": "NOTE",
                    "Conversion Price Formula": "MIN(Cap/PreMoneyShares, RoundPrice*(1-Discount))",
                    "Shares Formula": "(Principal+AccruedInterest)/ConversionPrice"
                },
                {
                    "Instrument": "SAFE Pre",
                    "Conversion Price Formula": "MIN(Cap/PreMoneyShares, RoundPrice*(1-Discount))",
                    "Shares Formula": "Amount/ConversionPrice"
                },
                {
                    "Instrument": "SAFE Post",
                    "Conversion Price Formula": "RoundPrice",
                    "Shares Formula": "Amount/RoundPrice"
                }
            ]
        else:
            preview_data = [
                {"Instrument": "NOTE", "Conversion Price Formula": "See Cap/Discount Logic", "Shares Formula": "Principal ÷ Conversion Price"},
                {"Instrument": "SAFE Pre", "Conversion Price Formula": "See Cap/Discount Logic", "Shares Formula": "Amount ÷ Conversion Price"},
                {"Instrument": "SAFE Post", "Conversion Price Formula": "Round Price", "Shares Formula": "Amount ÷ Round Price"}
            ]
        
        self.create_section(
            worksheet,
            "Conversion Preview",
            preview_data,
            ["Instrument", "Conversion Price Formula", "Shares Formula"],
            table_name="tbl_ConversionPreview"
        )
    
    def _apply_formatting(self, worksheet: Any) -> None:
        """Apply formatting to the worksheet."""
        from capio.formula_helpers.formatters import create_formatted_cell
        
        # Freeze first row
        worksheet.freeze_panes(1, 0)
        
        # Create format objects
        currency_format = create_formatted_cell(self.workbook, "currency")
        percent_format = create_formatted_cell(self.workbook, "percent")
        decimal_format = create_formatted_cell(self.workbook, "decimal")
        
        # Set column widths with proper formatting
        worksheet.set_column(0, 0, 25)  # Holder
        worksheet.set_column(1, 1, 15, currency_format)  # Principal/Amount - currency format
        worksheet.set_column(2, 2, 15, percent_format)  # Interest Rate/Cap - percent format
        worksheet.set_column(3, 3, 15, percent_format)  # Maturity Date/Discount - percent format
        worksheet.set_column(4, 4, 15, currency_format)  # Cap/Is MFN - currency format
        worksheet.set_column(5, 5, 15, percent_format)  # Discount/Is Post Money - percent format
        worksheet.set_column(6, 6, 20)  # Conversion Triggers
        worksheet.set_column(7, 7, 15)  # Status
