"""Parameters sheet builder for round parameters and configuration."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from .base import BaseSheetBuilder


class ParametersBuilder(BaseSheetBuilder):
    """Build Parameters sheet with round parameters and configuration."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Parameters sheet."""
        worksheet = self.workbook.add_worksheet("Parameters")
        
        # Header
        self.write_header(worksheet, "Round Parameters & Configuration", bold=True)
        self.add_spacer(worksheet)
        
        # Create parameter sections
        self._create_round_index(worksheet, data)
        self._create_round_parameters(worksheet, data, include_formulas)
        self._create_global_parameters(worksheet, include_formulas)
        self._create_policy_flags(worksheet, include_formulas)
        self._add_lookup_helpers(worksheet, include_formulas)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _create_round_index(self, worksheet: Any, data: Dict[str, Any]) -> None:
        """Create round index table."""
        round_index_data = []
        for i, round_data in enumerate(data.get("rounds", [])):
            round_name = round_data.get("round_name", f"Round {i+1}")
            table_name = f"tbl_Round{i+1}_Params"
            round_index_data.append({
                "Round": round_name,
                "Table Name": table_name,
                "Start Row": self.current_row + 3 + i * 20  # Approximate
            })
        
        self.create_section(
            worksheet,
            "Round Index",
            round_index_data,
            ["Round", "Table Name", "Start Row"],
            table_name="tbl_RoundIndex"
        )
    
    def _create_round_parameters(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create round-specific parameter tables."""
        for i, round_data in enumerate(data.get("rounds", [])):
            round_name = round_data.get("round_name", f"Round {i+1}")
            
            # Build comprehensive parameter list
            all_params = []
            
            # Add existing params from JSON
            params = round_data.get("params", [])
            for param in params:
                all_params.append({
                    "key": param.get("key", ""),
                    "value": param.get("value", "")
                })
            
            # Add computed parameters
            all_params.extend([
                {"key": "round_name", "value": round_name},
                {"key": "round_date", "value": round_data.get("round_date", "")},
                {"key": "pre_money_valuation", "value": round_data.get("pre_money_valuation", 0)},
                {"key": "post_money_valuation", "value": round_data.get("post_money_valuation", 0)},
                {"key": "new_money", "value": round_data.get("new_money", 0)},
                {"key": "price_per_share", "value": round_data.get("price_per_share", 0)},
                {"key": "currency", "value": round_data.get("currency", "USD")},
            ])
            
            # Add ESOP parameters
            esop_target_post = next((p.get("value", 0) for p in params if p.get("key") == "esop_target_pct_post"), 0)
            all_params.extend([
                {"key": "esop_target_pct_pre", "value": 0},  # Will be calculated
                {"key": "esop_target_pct_post", "value": esop_target_post},
                {"key": "esop_refresh_shares", "value": 0},  # Will be calculated
            ])
            
            # Add convertible conversion flags
            has_notes = any(note.get("conversion_triggers", []) for note in data.get("notes", []))
            has_safes = any(safe.get("conversion_triggers", []) for safe in data.get("safes", []))
            all_params.extend([
                {"key": "convertibles_convert", "value": has_notes or has_safes},
                {"key": "warrants_exercise", "value": len(data.get("warrants", [])) > 0},
            ])
            
            # Add anti-dilution parameters
            all_params.extend([
                {"key": "anti_dilution_type", "value": "broad_based_weighted_average"},
                {"key": "anti_dilution_denominator_includes_pool", "value": True},
            ])
            
            # Add pro-rata parameters
            all_params.extend([
                {"key": "pro_rata_enabled", "value": True},
                {"key": "pro_rata_method", "value": "same_class"},
            ])
            
            self.create_section(
                worksheet,
                f"{round_name} Parameters",
                all_params,
                ["key", "value"],
                table_name=f"tbl_Round{i+1}_Params"
            )
    
    def _create_global_parameters(self, worksheet: Any, include_formulas: bool) -> None:
        """Create global parameters section."""
        global_params = [
            {"key": "company_name", "value": "Example Company Inc."},
            {"key": "jurisdiction", "value": "Delaware"},
            {"key": "authorized_shares", "value": 100000000},
            {"key": "par_value", "value": 0.001},
            {"key": "default_currency", "value": "USD"},
            {"key": "fiscal_year_end", "value": "December 31"},
        ]
        
        self.create_section(
            worksheet,
            "Global Parameters",
            global_params,
            ["key", "value"],
            table_name="tbl_GlobalParams"
        )
    
    def _create_policy_flags(self, worksheet: Any, include_formulas: bool) -> None:
        """Create policy flags section."""
        policy_flags = [
            {"key": "anti_dilution_enabled", "value": True, "description": "Enable anti-dilution protection"},
            {"key": "pro_rata_enabled", "value": True, "description": "Enable pro-rata rights"},
            {"key": "drag_along_enabled", "value": True, "description": "Enable drag-along rights"},
            {"key": "tag_along_enabled", "value": True, "description": "Enable tag-along rights"},
            {"key": "pay_to_play_enabled", "value": False, "description": "Enable pay-to-play provisions"},
            {"key": "redemption_rights_enabled", "value": False, "description": "Enable redemption rights"},
        ]
        
        self.create_section(
            worksheet,
            "Policy Flags",
            policy_flags,
            ["key", "value", "description"],
            table_name="tbl_PolicyFlags"
        )
    
    def _add_lookup_helpers(self, worksheet: Any, include_formulas: bool) -> None:
        """Add lookup helper formulas."""
        if include_formulas:
            helper_data = [
                {
                    "Formula Name": "Get Round Parameter",
                    "Formula": '=XLOOKUP("RoundName", Data!tbl_Rounds[RoundName], Data!tbl_Rounds[PricePerShare], 0)',
                    "Description": "Get round parameter from Data sheet"
                },
                {
                    "Formula Name": "Get Holder Shares",
                    "Formula": '=SUMIFS(Data!tbl_Issuances[NewShares], Data!tbl_Issuances[HolderName], "HolderName", Data!tbl_Issuances[Round], "RoundName")',
                    "Description": "Get total shares for holder in specific round"
                },
                {
                    "Formula Name": "Get Investment Amount",
                    "Formula": '=SUMIFS(Data!tbl_Issuances[InvestmentAmount], Data!tbl_Issuances[HolderName], "HolderName", Data!tbl_Issuances[Round], "RoundName")',
                    "Description": "Get total investment amount for holder in specific round"
                },
                {
                    "Formula Name": "Get Conversion Shares",
                    "Formula": '=SUMIFS(Data!tbl_Conversions[SharesConverted], Data!tbl_Conversions[HolderName], "HolderName", Data!tbl_Conversions[Round], "RoundName")',
                    "Description": "Get converted shares for holder in specific round"
                },
                {
                    "Formula Name": "Get Exercise Shares",
                    "Formula": '=SUMIFS(Data!tbl_Exercises[SharesExercised], Data!tbl_Exercises[HolderName], "HolderName", Data!tbl_Exercises[Round], "RoundName")',
                    "Description": "Get exercised shares for holder in specific round"
                },
                {
                    "Formula Name": "Get Total Outstanding Convertibles",
                    "Formula": '=SUM(Data!tbl_Notes[Principal]) + SUM(Data!tbl_SAFEs[Amount])',
                    "Description": "Get total outstanding convertible instruments"
                }
            ]
        else:
            helper_data = [
                {"Formula Name": "Get Round Parameter", "Formula": "XLOOKUP formula", "Description": "Get round parameter from Data sheet"},
                {"Formula Name": "Get Holder Shares", "Formula": "SUMIFS formula", "Description": "Get total shares for holder in specific round"},
                {"Formula Name": "Get Investment Amount", "Formula": "SUMIFS formula", "Description": "Get total investment amount for holder in specific round"},
                {"Formula Name": "Get Conversion Shares", "Formula": "SUMIFS formula", "Description": "Get converted shares for holder in specific round"},
                {"Formula Name": "Get Exercise Shares", "Formula": "SUMIFS formula", "Description": "Get exercised shares for holder in specific round"},
                {"Formula Name": "Get Total Outstanding Convertibles", "Formula": "SUM formula", "Description": "Get total outstanding convertible instruments"}
            ]
        
        self.create_section(
            worksheet,
            "Lookup Helper Formulas",
            helper_data,
            ["Formula Name", "Formula", "Description"],
            table_name="tbl_ParametersLookupHelpers"
        )
    
    def _apply_formatting(self, worksheet: Any) -> None:
        """Apply formatting to the worksheet."""
        # Freeze first row
        worksheet.freeze_panes(1, 0)
        
        # Set column widths
        worksheet.set_column(0, 0, 25)  # key/Formula Name
        worksheet.set_column(1, 1, 20)  # value/Formula
        worksheet.set_column(2, 2, 30)  # description/Additional
