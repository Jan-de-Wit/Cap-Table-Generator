"""Parameters sheet builder for round parameters and configuration."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from .base import BaseSheetBuilder


class ParametersBuilder(BaseSheetBuilder):
    """Build Parameters sheet with round parameters and policy configuration."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Parameters sheet."""
        worksheet = self.workbook.add_worksheet("Parameters")
        
        # Header
        self.write_header(worksheet, "Round Parameters & Configuration", bold=True)
        self.add_spacer(worksheet)
        
        # Create parameter sections
        self._create_round_parameters(worksheet, data, include_formulas)
        self._create_policy_settings(worksheet, data, include_formulas)
        self._create_anti_dilution_settings(worksheet, data, include_formulas)
        self._create_esop_settings(worksheet, data, include_formulas)
        self._create_conversion_settings(worksheet, data, include_formulas)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _create_round_parameters(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create round parameters section."""
        round_params = []
        
        for round_data in data.get("rounds", []):
            round_name = round_data.get("round_name", "")
            params = round_data.get("params", [])
            
            # Extract common parameters
            esop_target_pre = next((p.get("value", 0) for p in params if p.get("key") == "esop_target_pct_pre"), 0)
            esop_target_post = next((p.get("value", 0) for p in params if p.get("key") == "esop_target_pct_post"), 0)
            anti_dilution_type = next((p.get("value", "broad_based_weighted_average") for p in params if p.get("key") == "anti_dilution_type"), "broad_based_weighted_average")
            pro_rata_enabled = next((p.get("value", True) for p in params if p.get("key") == "pro_rata_enabled"), True)
            convertibles_convert = next((p.get("value", True) for p in params if p.get("key") == "convertibles_convert"), True)
            warrants_exercise = next((p.get("value", True) for p in params if p.get("key") == "warrants_exercise"), True)
            pay_to_play_enabled = next((p.get("value", False) for p in params if p.get("key") == "pay_to_play_enabled"), False)
            redemption_rights = next((p.get("value", False) for p in params if p.get("key") == "redemption_rights"), False)
            
            round_params.append({
                "Round": round_name,
                "Date": round_data.get("round_date", ""),
                "Pre-Money Valuation": round_data.get("pre_money_valuation", 0),
                "New Money": round_data.get("new_money", 0),
                "Post-Money Valuation": round_data.get("post_money_valuation", 0),
                "Price per Share": round_data.get("price_per_share", 0),
                "ESOP Target % (Pre)": esop_target_pre,
                "ESOP Target % (Post)": esop_target_post,
                "Anti-Dilution Type": anti_dilution_type,
                "Pro Rata Enabled": pro_rata_enabled,
                "Convertibles Convert": convertibles_convert,
                "Warrants Exercise": warrants_exercise,
                "Pay-to-Play": pay_to_play_enabled,
                "Redemption Rights": redemption_rights
            })
        
        self.create_section(
            worksheet,
            "Round Parameters",
            round_params,
            ["Round", "Date", "Pre-Money Valuation", "New Money", "Post-Money Valuation", "Price per Share", 
             "ESOP Target % (Pre)", "ESOP Target % (Post)", "Anti-Dilution Type", "Pro Rata Enabled", 
             "Convertibles Convert", "Warrants Exercise", "Pay-to-Play", "Redemption Rights"],
            table_name="tbl_RoundParameters",
            column_formats={
                "Pre-Money Valuation": "currency",
                "New Money": "currency",
                "Post-Money Valuation": "currency",
                "Price per Share": "currency",
                "ESOP Target % (Pre)": "percent",
                "ESOP Target % (Post)": "percent"
            }
        )
    
    def _create_policy_settings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create policy settings section."""
        policy_data = [
            {"Policy": "Fully Diluted Basis", "Value": "Treasury Method", "Description": "Method for calculating FD shares"},
            {"Policy": "Option Pool Treatment", "Value": "Pre-Money", "Description": "Whether pool dilutes existing or new investors"},
            {"Policy": "SAFE Framework", "Value": "Pre-Money", "Description": "Pre-money vs post-money SAFE framework"},
            {"Policy": "Anti-Dilution Denominator", "Value": "Includes Pool", "Description": "Whether option pool included in anti-dilution denominator"},
            {"Policy": "Conversion Triggers", "Value": "Qualified Financing", "Description": "Automatic conversion triggers"},
            {"Policy": "Vesting Acceleration", "Value": "Double Trigger", "Description": "Single or double trigger acceleration"},
            {"Policy": "Transfer Restrictions", "Value": "ROFR + Co-Sale", "Description": "Right of first refusal and co-sale rights"},
            {"Policy": "Drag-Along Threshold", "Value": "Majority", "Description": "Threshold for drag-along rights"}
        ]
        
        self.create_section(
            worksheet,
            "Policy Settings",
            policy_data,
            ["Policy", "Value", "Description"],
            table_name="tbl_PolicySettings"
        )
    
    def _create_anti_dilution_settings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create anti-dilution settings section."""
        anti_dilution_data = [
            {"Setting": "Broad-Based Weighted Average", "Formula_Value": "CP2 = CP1 × (A + (C/CP1)) / (A + (C/Pnew))", "Description": "Standard anti-dilution formula"},
            {"Setting": "Narrow-Based Weighted Average", "Formula_Value": "CP2 = CP1 × (A + (C/CP1)) / (A + (C/Pnew))", "Description": "Excludes option pool from denominator"},
            {"Setting": "Full Ratchet", "Formula_Value": "CP2 = MIN(CP1, Pnew)", "Description": "Most aggressive anti-dilution protection"},
            {"Setting": "Adjustment Threshold", "Formula_Value": "10%", "Description": "Minimum price reduction to trigger adjustment"},
            {"Setting": "Denominator Includes Pool", "Formula_Value": "Yes", "Description": "Whether option pool included in denominator A"},
            {"Setting": "Denominator Includes Treasury", "Formula_Value": "No", "Description": "Whether treasury shares included in denominator A"}
        ]
        
        self.create_section(
            worksheet,
            "Anti-Dilution Settings",
            anti_dilution_data,
            ["Setting", "Formula_Value", "Description"],
            table_name="tbl_AntiDilutionSettings"
        )
    
    def _create_esop_settings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create ESOP settings section."""
        esop_data = [
            {"Setting": "Target Pool Size", "Value": "15%", "Description": "Target ESOP percentage of FD shares"},
            {"Setting": "Pool Refresh Policy", "Value": "Pre-Money", "Description": "When pool is refreshed relative to round"},
            {"Setting": "Vesting Schedule", "Value": "4 years, 1-year cliff", "Description": "Standard vesting schedule"},
            {"Setting": "Exercise Window", "Value": "90 days", "Description": "Post-termination exercise window"},
            {"Setting": "Early Exercise", "Value": "Allowed", "Description": "Whether early exercise is permitted"},
            {"Setting": "Net Exercise", "Value": "Allowed", "Description": "Whether net exercise is permitted"},
            {"Setting": "Repurchase Rights", "Value": "At Cost", "Description": "Company repurchase rights for unvested shares"}
        ]
        
        self.create_section(
            worksheet,
            "ESOP Settings",
            esop_data,
            ["Setting", "Value", "Description"],
            table_name="tbl_ESOPSettings"
        )
    
    def _create_conversion_settings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create conversion settings section."""
        conversion_data = [
            {"Instrument": "Convertible Notes", "Conversion Price": "MIN(Cap/PreMoneyShares, RoundPrice*(1-Discount))", "Description": "Better of cap or discount"},
            {"Instrument": "SAFE Pre-Money", "Conversion Price": "MIN(Cap/PreMoneyShares, RoundPrice*(1-Discount))", "Description": "Better of cap or discount"},
            {"Instrument": "SAFE Post-Money", "Conversion Price": "RoundPrice", "Description": "Round price"},
            {"Instrument": "Warrants", "Conversion Price": "Strike Price", "Description": "Fixed exercise price"},
            {"Instrument": "Options", "Conversion Price": "Strike Price", "Description": "Fixed exercise price"},
            {"Instrument": "Preferred Stock", "Conversion Price": "1:1 (with anti-dilution)", "Description": "1:1 conversion with anti-dilution adjustments"}
        ]
        
        self.create_section(
            worksheet,
            "Conversion Settings",
            conversion_data,
            ["Instrument", "Conversion Price", "Description"],
            table_name="tbl_ConversionSettings"
        )
    
    def _apply_formatting(self, worksheet: Any) -> None:
        """Apply formatting to the worksheet."""
        from capio.formula_helpers.formatters import create_formatted_cell
        
        # Freeze first row
        worksheet.freeze_panes(1, 0)
        
        # Create format objects
        currency_format = create_formatted_cell(self.workbook, "currency")
        percent_format = create_formatted_cell(self.workbook, "percent")
        
        # Set column widths with proper formatting
        worksheet.set_column(0, 0, 25)  # Round/Policy/Setting/Instrument
        worksheet.set_column(1, 1, 20)  # Date/Value/Formula
        worksheet.set_column(2, 2, 15, currency_format)  # Pre-Money Valuation - currency format
        worksheet.set_column(3, 3, 15, currency_format)  # New Money - currency format
        worksheet.set_column(4, 4, 15, currency_format)  # Post-Money Valuation - currency format
        worksheet.set_column(5, 5, 15, currency_format)  # Price per Share - currency format
        worksheet.set_column(6, 6, 15, percent_format)  # ESOP Target % (Pre) - percent format
        worksheet.set_column(7, 7, 15, percent_format)  # ESOP Target % (Post) - percent format
        worksheet.set_column(8, 8, 20)  # Additional columns