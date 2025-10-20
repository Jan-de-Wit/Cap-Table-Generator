"""Metadata sheet builder for README and generation info."""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List

import pandas as pd

from .base import BaseSheetBuilder


class MetadataBuilder(BaseSheetBuilder):
    """Build Metadata sheet with generation info and README."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Metadata sheet."""
        worksheet = self.workbook.add_worksheet("Metadata")
        
        # Header
        self.write_header(worksheet, "Cap Table Generator - Metadata & README", bold=True)
        self.add_spacer(worksheet)
        
        # Create metadata sections
        self._create_generation_info(worksheet, include_formulas)
        self._create_event_summary(worksheet, data)
        self._create_stakeholder_summary(worksheet, data)
        self._create_round_summary(worksheet, data)
        self._create_instructions(worksheet)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _create_generation_info(self, worksheet: Any, include_formulas: bool) -> None:
        """Create generation information section."""
        generation_data = [
            {"Field": "Generated At", "Value": datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")},
            {"Field": "Generator Version", "Value": "2.0.0"},
            {"Field": "Excel Engine", "Value": "xlsxwriter"},
            {"Field": "Formulas Enabled", "Value": include_formulas},
            {"Field": "Sheet Count", "Value": 7},
            {"Field": "Event Types Supported", "Value": 15}
        ]
        
        self.create_section(
            worksheet,
            "Generation Information",
            generation_data,
            ["Field", "Value"],
            table_name="tbl_GenerationInfo"
        )
    
    def _create_event_summary(self, worksheet: Any, data: Dict[str, Any]) -> None:
        """Create event summary section."""
        event_counts = {
            "RoundClose": len(data.get("rounds", [])),
            "SecurityIssue": len(data.get("issuances", [])),
            "PoolIncrease": len([i for i in data.get("issuances", []) if i.get("issuance_type") == "ESOP"]),
            "Conversion": len(data.get("conversions", [])),
            "Exercise": len(data.get("exercises", [])),
            "Transfer": len(data.get("transfers", [])),
            "Repurchase": len(data.get("repurchases", [])),
            "Redemption": len(data.get("redemptions", [])),
            "Split": len(data.get("splits", [])),
            "Rebase": len(data.get("rebases", [])),
            "Merge": len(data.get("merges", [])),
            "TenderOffer": len(data.get("tender_offers", [])),
            "ChangeOfControl": len(data.get("change_of_control", [])),
            "TokenGenerationEvent": len(data.get("token_generation", [])),
            "Forfeiture": len(data.get("forfeitures", []))
        }
        
        event_summary_data = [
            {"Event Type": event_type, "Count": count}
            for event_type, count in event_counts.items()
        ]
        
        self.create_section(
            worksheet,
            "Event Summary",
            event_summary_data,
            ["Event Type", "Count"],
            table_name="tbl_EventSummary"
        )
    
    def _create_stakeholder_summary(self, worksheet: Any, data: Dict[str, Any]) -> None:
        """Create stakeholder summary section."""
        # Group stakeholders by group
        group_counts = {}
        for holder in data.get("shareholders", []):
            group = holder.get("group", "Other")
            group_counts[group] = group_counts.get(group, 0) + 1
        
        stakeholder_summary_data = [
            {"Group": group, "Count": count}
            for group, count in sorted(group_counts.items())
        ]
        
        self.create_section(
            worksheet,
            "Stakeholder Summary",
            stakeholder_summary_data,
            ["Group", "Count"],
            table_name="tbl_StakeholderSummary"
        )
    
    def _create_round_summary(self, worksheet: Any, data: Dict[str, Any]) -> None:
        """Create round summary section."""
        round_summary_data = []
        for round_data in data.get("rounds", []):
            round_summary_data.append({
                "Round": round_data.get("round_name", ""),
                "Date": round_data.get("round_date", ""),
                "Pre-Money Valuation": round_data.get("pre_money_valuation", 0),
                "New Money": round_data.get("new_money", 0),
                "Post-Money Valuation": round_data.get("post_money_valuation", 0),
                "Price per Share": round_data.get("price_per_share", 0)
            })
        
        self.create_section(
            worksheet,
            "Round Summary",
            round_summary_data,
            ["Round", "Date", "Pre-Money Valuation", "New Money", "Post-Money Valuation", "Price per Share"],
            table_name="tbl_RoundSummary"
        )
    
    def _create_instructions(self, worksheet: Any) -> None:
        """Create instructions section."""
        instructions_data = [
            {"Section": "Cap Table", "Description": "Round-by-round ownership view with formulas"},
            {"Section": "Transactions", "Description": "Complete chronological event log"},
            {"Section": "Holdings", "Description": "Current holdings by stakeholder"},
            {"Section": "Convertibles", "Description": "Notes, SAFEs, warrants, options tracking"},
            {"Section": "Waterfall", "Description": "Liquidation preference waterfall simulation"},
            {"Section": "Parameters", "Description": "Round parameters, policies, configuration"},
            {"Section": "Audit", "Description": "Formula-driven verification and parity checks"},
            {"Section": "Metadata", "Description": "Generation info and README (this sheet)"}
        ]
        
        self.create_section(
            worksheet,
            "Instructions",
            instructions_data,
            ["Section", "Description"],
            table_name="tbl_Instructions"
        )
    
    def _apply_formatting(self, worksheet: Any) -> None:
        """Apply formatting to the worksheet."""
        # Freeze first row
        worksheet.freeze_panes(1, 0)
        
        # Set column widths
        worksheet.set_column(0, 0, 25)  # Field/Section/Group/Round
        worksheet.set_column(1, 1, 20)  # Value/Description/Count/Date
        worksheet.set_column(2, 2, 15)  # Additional columns
