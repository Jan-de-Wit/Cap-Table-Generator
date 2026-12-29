"""Cap Table sheet builder (refactored from existing implementation)."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from .base import BaseSheetBuilder


class CapTableBuilder(BaseSheetBuilder):
    """Build Cap Table sheet with round-by-round ownership view."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Cap Table sheet."""
        worksheet = self.workbook.add_worksheet("Cap Table")
        
        rounds_data = data.get("rounds", [])
        shareholders_data = data.get("shareholders", [])
        
        # Group shareholders by group
        grouped_shareholders = {}
        for holder in shareholders_data:
            group = holder.get("group", "Other")
            if group not in grouped_shareholders:
                grouped_shareholders[group] = []
            grouped_shareholders[group].append(holder)
        
        # Headers - Column A: Shareholders, then 4 columns per round + 1 spacer
        worksheet.write(0, 0, "Shareholders")
        
        # Add round headers with proper 4-column blocks + spacer
        col_offset = 1
        
        # Format headers
        header_format = self.workbook.add_format({"bold": True, "align": "center", "bg_color": "#D0D0D0"})
        subheader_format = self.workbook.add_format({"bold": True, "align": "center"})
        spacer_format = self.workbook.add_format({"bg_color": "#F0F0F0"})
        
        worksheet.write(0, 0, "Shareholders", header_format)
        
        for i, round_data in enumerate(rounds_data):
            round_name = round_data.get("round_name", f"Round {i+1}")
            round_col_start = col_offset + i*5  # 4 columns + 1 spacer
            
            # Round name spans across 4 columns (not including spacer)
            worksheet.merge_range(0, round_col_start, 0, round_col_start + 3, round_name, header_format)
            
            # Sub-headers for each round
            worksheet.write(1, round_col_start, "Start (#)", subheader_format)
            worksheet.write(1, round_col_start + 1, "New (#)", subheader_format)
            worksheet.write(1, round_col_start + 2, "Total (#)", subheader_format)
            worksheet.write(1, round_col_start + 3, "(%)", subheader_format)
            
            # Spacer column header (empty)
            worksheet.write(1, round_col_start + 4, "", spacer_format)
        
        # Add stakeholder rows grouped by category
        current_row = 2  # Start after headers
        group_format = self.workbook.add_format({"bold": True, "bg_color": "#E0E0E0", "border": 1})
        stakeholder_format = self.workbook.add_format({"indent": 1})
        
        stakeholder_rows: List[int] = []
        for group_name, holders in grouped_shareholders.items():
            # Group header
            worksheet.write(current_row, 0, group_name, group_format)
            current_row += 1
            
            # Stakeholder rows
            for holder in holders:
                holder_name = holder.get("holder_name", holder.get("holder_id", "Unknown"))
                worksheet.write(current_row, 0, holder_name, stakeholder_format)
                
                if include_formulas:
                    # For each round, create formulas
                    for i, round_data in enumerate(rounds_data):
                        round_col_start = col_offset + i*5  # 4 columns + 1 spacer
                        round_name = round_data.get("round_name", f"Round {i+1}")
                        
                        # Start (#) formula
                        if i == 0:
                            # First round: Start shares = 0 (no previous shares)
                            worksheet.write_formula(
                                current_row, round_col_start,
                                '=0'
                            )
                        else:
                            # Subsequent rounds: Start = previous round's TOTAL (end shares)
                            prev_round_total_col = round_col_start - 3  # Total column of previous round (3 columns back)
                            worksheet.write_formula(
                                current_row, round_col_start,
                                f'=IFERROR({chr(65+prev_round_total_col)}{current_row+1}, 0)'
                            )
                        
                        # New (#) formula - sum shares from issuances for this holder and round
                        stakeholder_cell = f'$A{current_row+1}'  # Stakeholder name in column A
                        round_cell = f'"{round_name}"'
                        
                        # Create formula to sum shares from Holdings sheet tbl_Issuances table
                        new_shares_formula = f'=SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Holder], {stakeholder_cell}, tbl_Issuances[Round], {round_cell})'
                        
                        worksheet.write_formula(
                            current_row, round_col_start + 1,
                            new_shares_formula
                        )
                        
                        # Total (#) formula
                        worksheet.write_formula(
                            current_row, round_col_start + 2,
                            f'=IFERROR({chr(65+round_col_start)}{current_row+1} + {chr(65+round_col_start+1)}{current_row+1}, 0)'
                        )
                        
                        # (%) formula - Total / Total shares in round
                        total_shares_formula = f'=SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Round], {round_cell})'
                        worksheet.write_formula(
                            current_row, round_col_start + 3,
                            f'=IF({total_shares_formula} > 0, {chr(65+round_col_start+2)}{current_row+1} / {total_shares_formula}, 0)'
                        )
                        
                        # Spacer column (empty)
                        worksheet.write(current_row, round_col_start + 4, "", spacer_format)
                else:
                    # Non-formula version with proper formatting
                    from capio.formula_helpers.formatters import write_formatted_value
                    total_shares = holder.get("total_shares", 0)
                    for i in range(len(rounds_data)):
                        round_col_start = col_offset + i*5
                        write_formatted_value(worksheet, current_row, round_col_start, total_shares, "shares", self.workbook)
                        write_formatted_value(worksheet, current_row, round_col_start + 1, 0, "shares", self.workbook)
                        write_formatted_value(worksheet, current_row, round_col_start + 2, total_shares, "shares", self.workbook)
                        write_formatted_value(worksheet, current_row, round_col_start + 3, 0, "percent", self.workbook)  # Will be calculated
                        worksheet.write(current_row, round_col_start + 4, "", spacer_format)
                
                # Track stakeholder row for percent backfill
                stakeholder_rows.append(current_row)
                current_row += 1
        
        # TOTAL row
        total_row = current_row
        worksheet.write(total_row, 0, "TOTAL", group_format)
        
        if include_formulas:
            # Total formulas for each round
            for i in range(len(rounds_data)):
                round_col_start = col_offset + i*5
                
                # Calculate the actual range of stakeholder rows
                if stakeholder_rows:
                    start_row = min(stakeholder_rows) + 1  # Convert to Excel 1-based
                    end_row = max(stakeholder_rows) + 1   # Convert to Excel 1-based
                    start_col_letter = chr(65 + round_col_start)
                    new_col_letter = chr(65 + round_col_start + 1)
                    total_col_letter = chr(65 + round_col_start + 2)
                    
                    worksheet.write_formula(
                        total_row, round_col_start,
                        f'=IFERROR(SUM({start_col_letter}{start_row}:{start_col_letter}{end_row}), 0)'
                    )
                    worksheet.write_formula(
                        total_row, round_col_start + 1,
                        f'=IFERROR(SUM({new_col_letter}{start_row}:{new_col_letter}{end_row}), 0)'
                    )
                    worksheet.write_formula(
                        total_row, round_col_start + 2,
                        f'=IFERROR(SUM({total_col_letter}{start_row}:{total_col_letter}{end_row}), 0)'
                    )
                else:
                    # No stakeholders, all zeros
                    worksheet.write_formula(total_row, round_col_start, '=0')
                    worksheet.write_formula(total_row, round_col_start + 1, '=0')
                    worksheet.write_formula(total_row, round_col_start + 2, '=0')
                
                # TOTAL row percentage is 1.0
                worksheet.write(total_row, round_col_start + 3, 1.0)
                # Spacer column
                worksheet.write(total_row, round_col_start + 4, "", spacer_format)

            # Backfill percentage formulas for stakeholder rows using the TOTAL row per round
            for i in range(len(rounds_data)):
                round_col_start = col_offset + i*5
                total_col_letter = chr(65 + round_col_start + 2)
                total_row_excel = total_row + 1
                for r in stakeholder_rows:
                    worksheet.write_formula(
                        r, round_col_start + 3,
                        f'=IFERROR({total_col_letter}{r+1}/${total_col_letter}${total_row_excel}, 0)'
                    )
        else:
            # Calculate totals manually with proper formatting
            from capio.formula_helpers.formatters import write_formatted_value
            total_shares = sum(h.get("total_shares", 0) for h in shareholders_data)
            for i in range(len(rounds_data)):
                round_col_start = col_offset + i*5
                write_formatted_value(worksheet, total_row, round_col_start, total_shares, "shares", self.workbook)
                write_formatted_value(worksheet, total_row, round_col_start + 1, 0, "shares", self.workbook)
                write_formatted_value(worksheet, total_row, round_col_start + 2, total_shares, "shares", self.workbook)
                write_formatted_value(worksheet, total_row, round_col_start + 3, 1.0, "percent", self.workbook)
                worksheet.write(total_row, round_col_start + 4, "", spacer_format)
        
        # Formatting
        worksheet.freeze_panes(2, 1)  # Freeze first row and column
        
        # Auto-fit columns
        worksheet.set_column(0, 0, 25)  # Shareholders column wider
        
        # Create format objects
        from capio.formula_helpers.formatters import create_formatted_cell
        shares_format = create_formatted_cell(self.workbook, "shares")
        percent_format = create_formatted_cell(self.workbook, "percent")
        
        for i in range(len(rounds_data)):
            round_col_start = col_offset + i*5
            # Data columns (Start, New, Total) - shares format
            for j in range(3):  # Start, New, Total columns
                worksheet.set_column(round_col_start + j, round_col_start + j, 12, shares_format)
            # Percent column
            worksheet.set_column(round_col_start + 3, round_col_start + 3, 12, percent_format)
            # Spacer column
            worksheet.set_column(round_col_start + 4, round_col_start + 4, 3, spacer_format)
