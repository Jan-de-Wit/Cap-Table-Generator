"""Waterfall sheet builder for liquidation preference waterfall simulation."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from .base import BaseSheetBuilder


class WaterfallBuilder(BaseSheetBuilder):
    """Build Waterfall sheet for liquidation preference simulation."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Waterfall sheet."""
        worksheet = self.workbook.add_worksheet("Waterfall")
        
        # Header
        self.write_header(worksheet, "Liquidation Preference Waterfall", bold=True)
        self.add_spacer(worksheet)
        
        # Create waterfall sections
        self._create_input_section(worksheet, include_formulas)
        self._create_preference_stack(worksheet, data, include_formulas)
        self._create_distribution_calculation(worksheet, data, include_formulas)
        self._create_scenario_analysis(worksheet, include_formulas)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _create_input_section(self, worksheet: Any, include_formulas: bool) -> None:
        """Create input section for waterfall simulation."""
        input_data = [
            {"Parameter": "Exit Value", "Value": 10000000, "Description": "Total proceeds from exit"},
            {"Parameter": "Exit Type", "Value": "Acquisition", "Description": "Type of exit event"},
            {"Parameter": "Scenario", "Value": "Base Case", "Description": "Analysis scenario"}
        ]
        
        self.create_section(
            worksheet,
            "Waterfall Inputs",
            input_data,
            ["Parameter", "Value", "Description"],
            table_name="tbl_WaterfallInputs",
            column_formats={
                "Value": "currency"
            }
        )
    
    def _create_preference_stack(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create liquidation preference stack."""
        # Build preference stack from shareholders data
        preference_data = []
        for holder in data.get("shareholders", []):
            if holder.get("security_class") == "PREFERRED":
                preference_data.append({
                    "Security Class": holder.get("security_class", ""),
                    "Holder": holder.get("holder_name", ""),
                    "Shares": holder.get("total_shares", 0),
                    "Liquidation Preference": holder.get("total_shares", 0),  # Simplified
                    "Participating": "Yes",  # Would need additional data
                    "Seniority": "Pari Passu"  # Would need additional data
                })
        
        self.create_section(
            worksheet,
            "Liquidation Preference Stack",
            preference_data,
            ["Security Class", "Holder", "Shares", "Liquidation Preference", "Participating", "Seniority"],
            table_name="tbl_PreferenceStack",
            column_formats={
                "Shares": "shares",
                "Liquidation Preference": "currency"
            }
        )
    
    def _create_distribution_calculation(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create distribution calculation section with proper waterfall logic."""
        if include_formulas:
            # Add comprehensive formula-based distribution calculation
            distribution_data = [
                {
                    "Step": "1. Senior Preferred (Non-Participating)",
                    "Amount": "=SUMIFS(tbl_PreferenceStack[Liquidation Preference], tbl_PreferenceStack[Seniority], \"Senior\", tbl_PreferenceStack[Participating], \"No\")",
                    "Remaining": "=INDEX(tbl_WaterfallInputs[Value], 1) - B17"  # Exit Value - Senior Preferred Amount
                },
                {
                    "Step": "2. Senior Preferred (Participating)",
                    "Amount": "=SUMIFS(tbl_PreferenceStack[Liquidation Preference], tbl_PreferenceStack[Seniority], \"Senior\", tbl_PreferenceStack[Participating], \"Yes\")",
                    "Remaining": "=C17 - B18"  # Previous Remaining - Senior Participating Amount
                },
                {
                    "Step": "3. Pari Passu Preferred (Non-Participating)", 
                    "Amount": "=SUMIFS(tbl_PreferenceStack[Liquidation Preference], tbl_PreferenceStack[Seniority], \"Pari Passu\", tbl_PreferenceStack[Participating], \"No\")",
                    "Remaining": "=C18 - B19"  # Previous Remaining - Pari Passu Non-Participating Amount
                },
                {
                    "Step": "4. Pari Passu Preferred (Participating)",
                    "Amount": "=SUMIFS(tbl_PreferenceStack[Liquidation Preference], tbl_PreferenceStack[Seniority], \"Pari Passu\", tbl_PreferenceStack[Participating], \"Yes\")",
                    "Remaining": "=C19 - B20"  # Previous Remaining - Pari Passu Participating Amount
                },
                {
                    "Step": "5. Junior Preferred",
                    "Amount": "=SUMIFS(tbl_PreferenceStack[Liquidation Preference], tbl_PreferenceStack[Seniority], \"Junior\")",
                    "Remaining": "=C20 - B21"  # Previous Remaining - Junior Amount
                },
                {
                    "Step": "6. Common Stock (As-Converted)",
                    "Amount": "=MAX(0, C21)",  # Previous Remaining
                    "Remaining": "=0"
                }
            ]
        else:
            distribution_data = [
                {"Step": "1. Senior Preferred (Non-Participating)", "Amount": "TBD", "Remaining": "TBD"},
                {"Step": "2. Senior Preferred (Participating)", "Amount": "TBD", "Remaining": "TBD"},
                {"Step": "3. Pari Passu Preferred (Non-Participating)", "Amount": "TBD", "Remaining": "TBD"},
                {"Step": "4. Pari Passu Preferred (Participating)", "Amount": "TBD", "Remaining": "TBD"},
                {"Step": "5. Junior Preferred", "Amount": "TBD", "Remaining": "TBD"},
                {"Step": "6. Common Stock (As-Converted)", "Amount": "TBD", "Remaining": "TBD"}
            ]
        
        self.create_section(
            worksheet,
            "Distribution Calculation",
            distribution_data,
            ["Step", "Amount", "Remaining"],
            table_name="tbl_DistributionSteps",
            column_formats={
                "Amount": "currency",
                "Remaining": "currency"
            }
        )
    
    def _create_scenario_analysis(self, worksheet: Any, include_formulas: bool) -> None:
        """Create scenario analysis section."""
        scenario_data = [
            {"Scenario": "Low Value", "Exit Value": 5000000, "Preferred Multiple": 1.0, "Common Value": 0},
            {"Scenario": "Base Case", "Exit Value": 10000000, "Preferred Multiple": 1.0, "Common Value": 5000000},
            {"Scenario": "High Value", "Exit Value": 50000000, "Preferred Multiple": 1.0, "Common Value": 45000000}
        ]
        
        self.create_section(
            worksheet,
            "Scenario Analysis",
            scenario_data,
            ["Scenario", "Exit Value", "Preferred Multiple", "Common Value"],
            table_name="tbl_Scenarios",
            column_formats={
                "Exit Value": "currency",
                "Preferred Multiple": "decimal",
                "Common Value": "currency"
            }
        )
    
    def _apply_formatting(self, worksheet: Any) -> None:
        """Apply formatting to the worksheet."""
        from capio.formula_helpers.formatters import create_formatted_cell
        
        # Freeze first row
        worksheet.freeze_panes(1, 0)
        
        # Create format objects
        shares_format = create_formatted_cell(self.workbook, "shares")
        currency_format = create_formatted_cell(self.workbook, "currency")
        decimal_format = create_formatted_cell(self.workbook, "decimal")
        
        # Set column widths with proper formatting
        worksheet.set_column(0, 0, 25)  # Step/Scenario
        worksheet.set_column(1, 1, 15, currency_format)  # Amount/Exit Value - currency format
        worksheet.set_column(2, 2, 15, currency_format)  # Remaining/Preferred Multiple - currency format
        worksheet.set_column(3, 3, 15, currency_format)  # Additional columns - currency format
