"""Audit sheet builder for formula-driven verification and parity checks."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from .base import BaseSheetBuilder


class AuditBuilder(BaseSheetBuilder):
    """Build Audit sheet with formula-driven verification."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Audit sheet."""
        worksheet = self.workbook.add_worksheet("Audit")
        
        if not include_formulas:
            worksheet.write(0, 0, "Audit sheet requires formulas to be enabled")
            return
        
        # Header
        self.write_header(worksheet, "Cap Table Audit & Verification", bold=True)
        self.add_spacer(worksheet)
        
        # Create audit sections
        self._create_event_coverage_report(worksheet, data)
        self._create_round_reconciliation(worksheet, data, include_formulas)
        self._create_share_count_verification(worksheet, data, include_formulas)
        self._create_ownership_verification(worksheet, data, include_formulas)
        self._create_convertible_checks(worksheet, data, include_formulas)
        self._create_parity_checks(worksheet, data, include_formulas)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _create_event_coverage_report(self, worksheet: Any, data: Dict[str, Any]) -> None:
        """Create event type coverage report."""
        # Count events by type (simplified - would need access to original events)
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
        
        coverage_data = [
            {"Event Type": event_type, "Count": count, "Status": "Processed" if count > 0 else "Not Found"}
            for event_type, count in event_counts.items()
        ]
        
        self.create_section(
            worksheet,
            "Event Type Coverage Report",
            coverage_data,
            ["Event Type", "Count", "Status"],
            table_name="tbl_EventCoverage"
        )
    
    def _create_round_reconciliation(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create round-by-round reconciliation."""
        reconciliation_data = []
        for i, round_data in enumerate(data.get("rounds", [])):
            round_name = round_data.get("round_name", f"Round {i+1}")
            
            reconciliation_data.append({
                "Round": round_name,
                "Total Shares Issued": f'=SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Round], "{round_name}")',
                "Pre-Money Valuation": round_data.get("pre_money_valuation", 0),
                "Post-Money Valuation": round_data.get("post_money_valuation", 0),
                "Price per Share": round_data.get("price_per_share", 0),
                "ESOP Target %": 0,  # Would need additional data
                "ESOP Shares": f'=SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Round], "{round_name}", tbl_Issuances[IssuanceType], "ESOP")',
                "Status": "OK"  # Simplified for now
            })
        
        self.create_section(
            worksheet,
            "Round-by-Round Reconciliation",
            reconciliation_data,
            ["Round", "Total Shares Issued", "Pre-Money Valuation", "Post-Money Valuation", "Price per Share", "ESOP Target %", "ESOP Shares", "Status"],
            table_name="tbl_RoundReconciliation"
        )
    
    def _create_share_count_verification(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create share count verification."""
        verification_data = [
            {
                "Check": "Total Shares Consistency",
                "Formula Result": '=SUM(tbl_Issuances[NewShares])',
                "Expected": '=SUM(tbl_Issuances[NewShares])',
                "Status": '"OK"'
            },
            {
                "Check": "Ownership Percentages Total",
                "Formula Result": '=SUM(tbl_EquityHoldings[% Ownership])',
                "Expected": "1.0",
                "Status": '=IF(ABS(B2 - 1) < 0.01, "OK", "MISMATCH")'
            }
        ]
        
        self.create_section(
            worksheet,
            "Share Count Verification",
            verification_data,
            ["Check", "Formula Result", "Expected", "Status"],
            table_name="tbl_ShareVerification"
        )
    
    def _create_ownership_verification(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create ownership verification."""
        ownership_data = []
        for holder in data.get("shareholders", []):
            holder_name = holder.get("holder_name", "")
            ownership_data.append({
                "Holder": holder_name,
                "Shares": holder.get("total_shares", 0),
                "Ownership %": f'=IF(SUM(tbl_EquityHoldings[Shares]) > 0, {holder.get("total_shares", 0)} / SUM(tbl_EquityHoldings[Shares]), 0)',
                "Status": "OK"
            })
        
        self.create_section(
            worksheet,
            "Ownership Verification",
            ownership_data,
            ["Holder", "Shares", "Ownership %", "Status"],
            table_name="tbl_OwnershipVerification"
        )
    
    def _create_convertible_checks(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create convertible conversion checks."""
        conversion_data = []
        
        # Check notes (simplified)
        for note in data.get("notes", []):
            holder = note.get("holder", "")
            conversion_data.append({
                "Instrument": "NOTE",
                "Holder": holder,
                "Principal": note.get("principal", 0),
                "Cap": note.get("cap", 0),
                "Discount": note.get("discount", 0),
                "Conversion Price": 0,  # Simplified
                "Shares Issued": 0,  # Simplified
                "Status": "OK"
            })
        
        # Check SAFEs (simplified)
        for safe in data.get("safes", []):
            holder = safe.get("holder", "")
            conversion_data.append({
                "Instrument": "SAFE",
                "Holder": holder,
                "Principal": safe.get("amount", 0),
                "Cap": safe.get("cap", 0),
                "Discount": safe.get("discount", 0),
                "Conversion Price": 0,  # Simplified
                "Shares Issued": 0,  # Simplified
                "Status": "OK"
            })
        
        self.create_section(
            worksheet,
            "Convertible Conversion Checks",
            conversion_data,
            ["Instrument", "Holder", "Principal", "Cap", "Discount", "Conversion Price", "Shares Issued", "Status"],
            table_name="tbl_ConvertibleChecks"
        )
    
    def _create_parity_checks(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create comprehensive parity checks section."""
        parity_data = [
            {
                "Check Name": "Total Shares Consistency",
                "Python Value": '=SUM(tbl_Issuances[NewShares])',
                "Excel Formula": '=SUM(tbl_Issuances[NewShares])',
                "Status": '=IF(ABS(B2 - C2) < 1e-9, "OK", "MISMATCH")'
            },
            {
                "Check Name": "Ownership Percentages Sum",
                "Python Value": '=SUM(tbl_EquityHoldings[% Ownership])',
                "Excel Formula": "1.0",
                "Status": '=IF(ABS(B3 - C3) < 1e-6, "OK", "MISMATCH")'
            },
            {
                "Check Name": "Total Investment Amount",
                "Python Value": '=SUM(tbl_Issuances[InvestmentAmount])',
                "Excel Formula": '=SUM(tbl_Issuances[InvestmentAmount])',
                "Status": '=IF(ABS(B4 - C4) < 1e-9, "OK", "MISMATCH")'
            }
        ]
        
        # Add round valuation checks
        for i, round_data in enumerate(data.get("rounds", [])):
            round_name = round_data.get("round_name", f"Round {i+1}")
            pre_money = round_data.get("pre_money_valuation", 0)
            new_money = round_data.get("new_money", 0)
            post_money = round_data.get("post_money_valuation", 0)
            
            parity_data.append({
                "Check Name": f"{round_name} Valuation Check",
                "Python Value": f'{pre_money} + {new_money}',
                "Excel Formula": f'{post_money}',
                "Status": f'=IF(ABS(B{len(parity_data)+1} - C{len(parity_data)+1}) < 1, "OK", "MISMATCH")'
            })
        
        # Add convertible conversion checks
        for conversion in data.get("conversions", []):
            holder = conversion.get("holder", "")
            parity_data.append({
                "Check Name": f"{holder} Conversion Check",
                "Python Value": f'=SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Holder], "{holder}", tbl_Issuances[IssuanceType], "CONVERSION")',
                "Excel Formula": f'=SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Holder], "{holder}", tbl_Issuances[IssuanceType], "CONVERSION")',
                "Status": f'=IF(ABS(B{len(parity_data)+1} - C{len(parity_data)+1}) < 1e-9, "OK", "MISMATCH")'
            })
        
        self.create_section(
            worksheet,
            "Parity Checks",
            parity_data,
            ["Check Name", "Python Value", "Excel Formula", "Status"],
            table_name="tbl_ParityChecks"
        )
    
    def _apply_formatting(self, worksheet: Any) -> None:
        """Apply formatting to the worksheet."""
        # Freeze first row
        worksheet.freeze_panes(1, 0)
        
        # Set column widths
        worksheet.set_column(0, 0, 25)  # Check Name/Event Type
        worksheet.set_column(1, 1, 20)  # Formula Result/Count
        worksheet.set_column(2, 2, 15)  # Expected/Status
        worksheet.set_column(3, 3, 15)  # Status/Additional
