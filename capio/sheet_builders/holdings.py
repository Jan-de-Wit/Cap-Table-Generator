"""Holdings sheet builder for current holdings breakdown."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from .base import BaseSheetBuilder


class HoldingsBuilder(BaseSheetBuilder):
    """Build Holdings sheet with current holdings by stakeholder."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Holdings sheet."""
        worksheet = self.workbook.add_worksheet("Holdings")
        
        # Header
        self.write_header(worksheet, "Current Holdings Breakdown", bold=True)
        self.add_spacer(worksheet)
        
        # Create issuances table first (needed for Cap Table formulas)
        self._create_issuances_table(worksheet, data, include_formulas)
        
        # Create holdings sections
        self._create_equity_holdings(worksheet, data, include_formulas)
        self._create_options_holdings(worksheet, data, include_formulas)
        self._create_convertibles_holdings(worksheet, data, include_formulas)
        self._create_warrants_holdings(worksheet, data, include_formulas)
        
        # Add summary
        self._add_holdings_summary(worksheet, data, include_formulas)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _create_issuances_table(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create issuances table for Cap Table formulas."""
        self.write_header(worksheet, "All Issuances (for Cap Table formulas)")
        
        issuances_data = []
        
        # Add equity issuances
        for issuance in data.get("issuances", []):
            issuances_data.append({
                "Round": issuance.get("round", ""),
                "Holder": issuance.get("holder_name", ""),
                "Group": issuance.get("group", ""),
                "NewShares": issuance.get("new_shares", 0),
                "IssuanceType": issuance.get("issuance_type", ""),
                "InvestmentAmount": issuance.get("investment_amount", 0),
                "PricePerShare": issuance.get("price_per_share", 0)
            })
        
        # Add conversions (if any)
        for conversion in data.get("conversions", []):
            # Only add if we have proper data
            if conversion.get("holder") and conversion.get("round"):
                issuances_data.append({
                    "Round": conversion.get("round", ""),
                    "Holder": conversion.get("holder", ""),
                    "Group": "Converted",
                    "NewShares": conversion.get("shares_converted", 0),
                    "IssuanceType": "CONVERSION",
                    "InvestmentAmount": 0,
                    "PricePerShare": conversion.get("conversion_price", 0)
                })
        
        # Add exercises (if any)
        for exercise in data.get("exercises", []):
            # Only add if we have proper data
            if exercise.get("holder") and exercise.get("round"):
                issuances_data.append({
                    "Round": exercise.get("round", ""),
                    "Holder": exercise.get("holder", ""),
                    "Group": "Exercised",
                    "NewShares": exercise.get("shares_exercised", 0),
                    "IssuanceType": "EXERCISE",
                    "InvestmentAmount": exercise.get("shares_exercised", 0) * exercise.get("exercise_price", 0),
                    "PricePerShare": exercise.get("exercise_price", 0)
                })
        
        self.create_section(
            worksheet,
            "Issuances",
            issuances_data,
            ["Round", "Holder", "Group", "NewShares", "IssuanceType", "InvestmentAmount", "PricePerShare"],
            table_name="tbl_Issuances",
            column_formats={
                "NewShares": "shares",
                "InvestmentAmount": "currency",
                "PricePerShare": "currency"
            }
        )
    
    def _create_equity_holdings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create equity holdings section."""
        equity_data = []
        for holder in data.get("shareholders", []):
            if holder.get("security_class") in ["COMMON", "PREFERRED"]:
                holder_name = holder.get("holder_name", "")
                shares = holder.get("total_shares", 0)
                price_per_share = holder.get("price_per_share", 0)
                
                equity_data.append({
                    "Holder": holder_name,
                    "Group": holder.get("group", ""),
                    "Security Class": holder.get("security_class", ""),
                    "Shares": shares,
                    "Cost Basis": price_per_share * shares,  # Will be replaced with formula if needed
                    "Current Value": 0,  # Will be replaced with formula if needed
                    "% Ownership": 0  # Will be replaced with formula if needed
                })
        
        # Create the table first
        self.create_section(
            worksheet,
            "Equity Holdings",
            equity_data,
            ["Holder", "Group", "Security Class", "Shares", "Cost Basis", "Current Value", "% Ownership"],
            table_name="tbl_EquityHoldings",
            column_formats={
                "Shares": "shares",
                "Cost Basis": "currency",
                "Current Value": "currency",
                "% Ownership": "percent"
            }
        )
        
        # Add formulas after table creation
        if include_formulas:
            # Calculate start_row based on the section structure
            # create_section writes: title (row N), spacer (row N+1), headers (row N+2), data (row N+3+)
            start_row = self.current_row - len(equity_data) - 3  # Go back to section title row
            self._add_equity_formulas(worksheet, start_row, len(equity_data))
    
    def _add_equity_formulas(self, worksheet: Any, start_row: int, num_rows: int) -> None:
        """Add formulas to equity holdings table."""
        for i in range(num_rows):
            row = start_row + 2 + i  # +2 for section title and header row
            
            # Cost Basis formula: Sum investment amounts for this holder
            holder_cell = f'A{row}'
            worksheet.write_formula(row - 1, 4, f'=SUMIFS(tbl_Issuances[InvestmentAmount], tbl_Issuances[Holder], {holder_cell})')
            
            # Current Value formula: Shares * current price (placeholder)
            worksheet.write_formula(row - 1, 5, f'=D{row} * 0')  # Placeholder for current valuation
            
            # % Ownership formula: Individual shares / Total shares
            worksheet.write_formula(row - 1, 6, f'=IF(SUM(tbl_EquityHoldings[Shares]) > 0, D{row} / SUM(tbl_EquityHoldings[Shares]), 0)')
    
    def _create_options_holdings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create options holdings section."""
        options_data = []
        for holder in data.get("shareholders", []):
            if holder.get("security_class") in ["OPTION_ISO", "OPTION_NSO", "RSA", "RSU"]:
                options_data.append({
                    "Holder": holder.get("holder_name", ""),
                    "Group": holder.get("group", ""),
                    "Security Class": holder.get("security_class", ""),
                    "Total Shares": holder.get("total_shares", 0),
                    "Vested Shares": 0,  # Will be calculated
                    "Unvested Shares": 0,  # Will be calculated
                    "Strike Price": holder.get("price_per_share", 0),
                    "Exercise Status": "Unexercised"
                })
        
        # Create the table first
        self.create_section(
            worksheet,
            "Options Holdings",
            options_data,
            ["Holder", "Group", "Security Class", "Total Shares", "Vested Shares", "Unvested Shares", "Strike Price", "Exercise Status"],
            table_name="tbl_OptionsHoldings",
            column_formats={
                "Total Shares": "shares",
                "Vested Shares": "shares",
                "Unvested Shares": "shares",
                "Strike Price": "currency"
            }
        )
        
        # Add formulas after table creation
        if include_formulas:
            # Calculate start_row based on the section structure
            # create_section writes: title (row N), spacer (row N+1), headers (row N+2), data (row N+3+)
            start_row = self.current_row - len(options_data) - 3  # Go back to section title row
            self._add_options_formulas(worksheet, start_row, len(options_data))
    
    def _add_options_formulas(self, worksheet: Any, start_row: int, num_rows: int) -> None:
        """Add formulas to options holdings table."""
        for i in range(num_rows):
            row = start_row + 2 + i  # +2 for section title and header row
            
            # Vested Shares formula: Assume 100% vested for now (would need vesting schedule data)
            worksheet.write_formula(row - 1, 4, f'=D{row}')  # Total shares = vested for now
            
            # Unvested Shares formula: Total - Vested
            worksheet.write_formula(row - 1, 5, f'=D{row} - E{row}')
            
            # Exercise Status formula: Check if exercised
            worksheet.write_formula(row - 1, 7, f'=IFERROR(SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Holder], A{row}, tbl_Issuances[IssuanceType], "EXERCISE"), 0)')
    
    def _create_convertibles_holdings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create convertibles holdings section."""
        convertibles_data = []
        
        # Add notes
        for note in data.get("notes", []):
            convertibles_data.append({
                "Holder": note.get("holder", ""),
                "Instrument Type": "NOTE",
                "Principal": note.get("principal", 0),
                "Interest Rate": note.get("interest", 0),
                "Maturity Date": note.get("maturity_date", ""),
                "Cap": note.get("cap", 0),
                "Discount": note.get("discount", 0),
                "Status": "Outstanding"
            })
        
        # Add SAFEs
        for safe in data.get("safes", []):
            convertibles_data.append({
                "Holder": safe.get("holder", ""),
                "Instrument Type": "SAFE",
                "Principal": safe.get("amount", 0),
                "Interest Rate": 0,
                "Maturity Date": "N/A",
                "Cap": safe.get("cap", 0),
                "Discount": safe.get("discount", 0),
                "Status": "Outstanding"
            })
        
        # Create the table first
        self.create_section(
            worksheet,
            "Convertible Instruments",
            convertibles_data,
            ["Holder", "Instrument Type", "Principal", "Interest Rate", "Maturity Date", "Cap", "Discount", "Status"],
            table_name="tbl_ConvertiblesHoldings",
            column_formats={
                "Principal": "currency",
                "Interest Rate": "percent",
                "Cap": "currency",
                "Discount": "percent"
            }
        )
        
        # Add formulas after table creation
        if include_formulas:
            # Calculate start_row based on the section structure
            # create_section writes: title (row N), spacer (row N+1), headers (row N+2), data (row N+3+)
            start_row = self.current_row - len(convertibles_data) - 3  # Go back to section title row
            self._add_convertibles_formulas(worksheet, start_row, len(convertibles_data))
    
    def _add_convertibles_formulas(self, worksheet: Any, start_row: int, num_rows: int) -> None:
        """Add formulas to convertibles holdings table."""
        for i in range(num_rows):
            row = start_row + 2 + i  # +2 for section title and header row
            
            # Status formula: Check if converted
            worksheet.write_formula(row - 1, 7, f'=IFERROR(SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Holder], A{row}, tbl_Issuances[IssuanceType], "CONVERSION"), "Outstanding")')
    
    def _create_warrants_holdings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create warrants holdings section."""
        warrants_data = []
        for holder in data.get("shareholders", []):
            if holder.get("security_class") == "WARRANT":
                warrants_data.append({
                    "Holder": holder.get("holder_name", ""),
                    "Group": holder.get("group", ""),
                    "Warrant Shares": holder.get("total_shares", 0),
                    "Exercise Price": holder.get("price_per_share", 0),
                    "Expiration": "TBD",  # Would need additional data
                    "Exercised": 0,  # Will be calculated
                    "Outstanding": holder.get("total_shares", 0)  # Will be calculated
                })
        
        # Create the table first
        self.create_section(
            worksheet,
            "Warrants Holdings",
            warrants_data,
            ["Holder", "Group", "Warrant Shares", "Exercise Price", "Expiration", "Exercised", "Outstanding"],
            table_name="tbl_WarrantsHoldings",
            column_formats={
                "Warrant Shares": "shares",
                "Exercise Price": "currency",
                "Exercised": "shares",
                "Outstanding": "shares"
            }
        )
        
        # Add formulas after table creation
        if include_formulas:
            # Calculate start_row based on the section structure
            # create_section writes: title (row N), spacer (row N+1), headers (row N+2), data (row N+3+)
            start_row = self.current_row - len(warrants_data) - 3  # Go back to section title row
            self._add_warrants_formulas(worksheet, start_row, len(warrants_data))
    
    def _add_warrants_formulas(self, worksheet: Any, start_row: int, num_rows: int) -> None:
        """Add formulas to warrants holdings table."""
        for i in range(num_rows):
            row = start_row + 2 + i  # +2 for section title and header row
            
            # Exercised formula: Sum exercised shares for this holder
            worksheet.write_formula(row - 1, 5, f'=IFERROR(SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Holder], A{row}, tbl_Issuances[IssuanceType], "EXERCISE"), 0)')
            
            # Outstanding formula: Total - Exercised
            worksheet.write_formula(row - 1, 6, f'=C{row} - F{row}')
    
    def _add_holdings_summary(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Add holdings summary section."""
        if include_formulas:
            summary_data = [
                {"Category": "Total Equity Shares", "Count": '=SUM(tbl_EquityHoldings[Shares])'},
                {"Category": "Total Options", "Count": '=SUM(tbl_OptionsHoldings[Total Shares])'},
                {"Category": "Total Convertibles", "Count": '=COUNT(tbl_ConvertiblesHoldings[Principal])'},
                {"Category": "Total Warrants", "Count": '=SUM(tbl_WarrantsHoldings[Warrant Shares])'},
            ]
        else:
            summary_data = [
                {"Category": "Total Equity Shares", "Count": sum(h.get("total_shares", 0) for h in data.get("shareholders", []) if h.get("security_class") in ["COMMON", "PREFERRED"])},
                {"Category": "Total Options", "Count": sum(h.get("total_shares", 0) for h in data.get("shareholders", []) if h.get("security_class") in ["OPTION_ISO", "OPTION_NSO", "RSA", "RSU"])},
                {"Category": "Total Convertibles", "Count": len(data.get("notes", [])) + len(data.get("safes", []))},
                {"Category": "Total Warrants", "Count": sum(h.get("total_shares", 0) for h in data.get("shareholders", []) if h.get("security_class") == "WARRANT")},
            ]
        
        self.create_section(
            worksheet,
            "Holdings Summary",
            summary_data,
            ["Category", "Count"],
            table_name="tbl_HoldingsSummary",
            column_formats={
                "Count": "integer"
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
        percent_format = create_formatted_cell(self.workbook, "percent")
        integer_format = create_formatted_cell(self.workbook, "integer")
        
        # Set column widths with proper formatting
        worksheet.set_column(0, 0, 25)  # Holder
        worksheet.set_column(1, 1, 15)  # Group
        worksheet.set_column(2, 2, 20)  # Security Class/Instrument Type
        worksheet.set_column(3, 3, 15, shares_format)  # Shares/Principal - shares format
        worksheet.set_column(4, 4, 15, currency_format)  # Cost Basis/Interest Rate - currency format
        worksheet.set_column(5, 5, 15, currency_format)  # Current Value/Maturity Date - currency format
        worksheet.set_column(6, 6, 15, percent_format)  # % Ownership/Cap - percent format
        worksheet.set_column(7, 7, 15)  # Additional columns
