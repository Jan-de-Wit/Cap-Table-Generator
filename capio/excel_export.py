from __future__ import annotations

import json
from io import BytesIO
from typing import Literal

import pandas as pd


def _write_df_as_table(xw: pd.ExcelWriter, sheet_name: str, df: pd.DataFrame, table_name: str = None) -> None:
    """Write DataFrame as Excel table with proper formatting."""
    df = df.copy()
    df.to_excel(xw, sheet_name=sheet_name, index=False, startrow=1, header=False)
    ws = xw.sheets[sheet_name]
    nrows, ncols = df.shape
    headers = [{"header": c} for c in df.columns]
    table_name = table_name or f"tbl_{sheet_name}"
    ws.add_table(0, 0, nrows, ncols - 1, {"name": table_name, "columns": headers})


def _extract_cap_table_data(events_df: pd.DataFrame) -> tuple[list[dict], list[dict], list[dict]]:
    """Extract rounds, shareholders, and issuances data from events DataFrame."""
    rounds_data = []
    shareholders_data = []
    issuances_data = []
    
    # Track shareholders by name (unique identifier)
    shareholders_by_name = {}
    current_round = None
    first_round_name = None
    
    # Sort events by sequence to process in chronological order
    events_df_sorted = events_df.sort_values('event_id')
    
    for _, event_row in events_df_sorted.iterrows():
        event_type = getattr(event_row.get("event_type"), "value", event_row.get("event_type"))
        
        # Parse payload - handle both dict and string representations
        payload = event_row.get("payload", {})
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except (json.JSONDecodeError, TypeError):
                payload = {}
        elif not isinstance(payload, dict):
            payload = {}
        
        if event_type == "RoundClose":
            round_name = payload.get("round_name", "Unknown Round")
            if first_round_name is None:
                first_round_name = round_name
            current_round = round_name
            
            round_data = {
                "round_name": round_name,
                "round_date": payload.get("round_date", ""),
                "pre_money_valuation": payload.get("pre_money_valuation", 0),
                "new_money": payload.get("new_money", 0),
                "post_money_valuation": payload.get("post_money_valuation", 0),
                "price_per_share": payload.get("price_per_share", 0),
                "currency": payload.get("currency", "USD"),
                "params": payload.get("params", [])
            }
            rounds_data.append(round_data)
        
        elif event_type == "SecurityIssue":
            holder_name = payload.get("holder_name", payload.get("holder_id", f"Holder_{len(shareholders_by_name)+1}"))
            group = payload.get("group", "Other")
            shares = payload.get("shares_issued", 0)
            
            # Use holder_name as unique identifier
            if holder_name not in shareholders_by_name:
                shareholders_by_name[holder_name] = {
                    "holder_name": holder_name,
                    "group": group,
                    "security_class": payload.get("security_class", "COMMON"),
                    "total_shares": 0,
                    "price_per_share": payload.get("price_per_share", 0)
                }
            
            # Add shares to total
            shareholders_by_name[holder_name]["total_shares"] += shares
            
            # Determine which round this issuance belongs to
            # If no round has been closed yet, it's initial shares (before first round)
            if current_round is None:
                issuance_round = "Initial"
            else:
                issuance_round = current_round
            
            # Add to issuances for this round
            issuances_data.append({
                "round": issuance_round,
                "holder_name": holder_name,
                "group": group,
                "new_shares": shares
            })
        
        elif event_type == "PoolIncrease":
            # Add ESOP as a special shareholder
            holder_name = payload.get("holder_name", "Employee Stock Option Pool")
            group = payload.get("group", "Founders & ESOP")
            shares = payload.get("shares_added", 0)
            
            if holder_name not in shareholders_by_name:
                shareholders_by_name[holder_name] = {
                    "holder_name": holder_name,
                    "group": group,
                    "security_class": "ESOP",
                    "total_shares": 0,
                    "price_per_share": 0
                }
            
            shareholders_by_name[holder_name]["total_shares"] += shares
            
            # Determine which round this issuance belongs to
            if current_round is None:
                issuance_round = "Initial"
            else:
                issuance_round = current_round
            
            issuances_data.append({
                "round": issuance_round,
                "holder_name": holder_name,
                "group": group,
                "new_shares": shares
            })
    
    # Convert shareholders dict to list
    for holder_name, data in shareholders_by_name.items():
        shareholders_data.append({
            "holder_name": holder_name,
            "group": data["group"],
            "security_class": data["security_class"],
            "total_shares": data["total_shares"],
            "price_per_share": data["price_per_share"]
        })
    
    return rounds_data, shareholders_data, issuances_data


def _create_parameters_sheet(wb, rounds_data: list[dict]) -> None:
    """Create Parameters sheet with vertical sections for each round."""
    params_ws = wb.add_worksheet("Parameters")
    
    # Round index table at the top
    params_ws.write(0, 0, "Round Index")
    params_ws.write(1, 0, "Round")
    params_ws.write(1, 1, "TableName")
    
    current_row = 2
    round_index_data = []
    
    for i, round_data in enumerate(rounds_data):
        round_name = round_data.get("round_name", f"Round {i+1}")
        table_name = f"tbl_Round{i+1}_Params"
        round_index_data.append({"Round": round_name, "TableName": table_name})
        
        # Write round index
        params_ws.write(current_row, 0, round_name)
        params_ws.write(current_row, 1, table_name)
        current_row += 1
    
    # Add some spacing
    current_row += 1
    
    # Create parameter tables for each round
    for i, round_data in enumerate(rounds_data):
        round_name = round_data.get("round_name", f"Round {i+1}")
        params = round_data.get("params", [])
        
        # Bold round heading
        params_ws.write(current_row, 0, round_name)
        params_ws.write(current_row, 0, round_name, wb.add_format({"bold": True}))
        current_row += 1
        
        # Header row
        params_ws.write(current_row, 0, "key")
        params_ws.write(current_row, 1, "value")
        current_row += 1
        
        # Parameter rows
        param_start_row = current_row
        for param in params:
            params_ws.write(current_row, 0, param.get("key", ""))
            params_ws.write(current_row, 1, param.get("value", ""))
            current_row += 1
        
        # Create table for this round's parameters
        param_count = len(params)
        if param_count > 0:
            table_name = f"tbl_Round{i+1}_Params"
            headers = [{"header": "key"}, {"header": "value"}]
            params_ws.add_table(
                param_start_row - 1, 0, param_start_row + param_count - 1, 1,
                {"name": table_name, "columns": headers}
            )
        
        # Add spacing between rounds
        current_row += 2
    
    # Create round index table
    if round_index_data:
        index_start_row = 2
        index_count = len(round_index_data)
        headers = [{"header": "Round"}, {"header": "TableName"}]
        params_ws.add_table(
            index_start_row - 1, 0, index_start_row + index_count - 1, 1,
            {"name": "RoundIndex", "columns": headers}
        )


def _create_data_map_sheet(xw: pd.ExcelWriter, shareholders_data: list[dict], issuances_data: list[dict]) -> None:
    """Create Data_Map sheet with normalized tables."""
    # Create stakeholders table
    stakeholders_df = pd.DataFrame(shareholders_data)
    if not stakeholders_df.empty:
        stakeholders_df = stakeholders_df[["holder_name", "group", "security_class", "total_shares"]]
        stakeholders_df.columns = ["Name", "Group", "Type", "TotalShares"]
        _write_df_as_table(xw, "Data_Map", stakeholders_df, "tbl_Stakeholders")
    
    # Create issuances table - place it below stakeholders table
    issuances_df = pd.DataFrame(issuances_data)
    if not issuances_df.empty:
        issuances_df = issuances_df[["round", "holder_name", "group", "new_shares"]]
        issuances_df.columns = ["Round", "Stakeholder", "Group", "NewShares"]
        
        # Write issuances table starting below stakeholders
        stakeholders_rows = len(stakeholders_df) + 3  # +3 for header and spacing
        issuances_df.to_excel(xw, sheet_name="Data_Map", index=False, startrow=stakeholders_rows, header=False)
        ws = xw.sheets["Data_Map"]
        nrows, ncols = issuances_df.shape
        headers = [{"header": c} for c in issuances_df.columns]
        ws.add_table(stakeholders_rows, 0, stakeholders_rows + nrows - 1, ncols - 1, 
                    {"name": "tbl_Issuances", "columns": headers})


def _create_cap_table_sheet(wb, rounds_data: list[dict], shareholders_data: list[dict], include_formulas: bool = True) -> None:
    """Create Cap Table sheet with grouped stakeholders and multi-round blocks."""
    cap_table_ws = wb.add_worksheet("Cap Table")
    
    # Group shareholders by group
    grouped_shareholders = {}
    for holder in shareholders_data:
        group = holder.get("group", "Other")
        if group not in grouped_shareholders:
            grouped_shareholders[group] = []
        grouped_shareholders[group].append(holder)
    
    # Headers - Column A: Shareholders, then 4 columns per round
    cap_table_ws.write(0, 0, "Shareholders")
    
    # Add round headers with proper 4-column blocks
    col_offset = 1
    
    # Format headers
    header_format = wb.add_format({"bold": True, "align": "center", "bg_color": "#D0D0D0"})
    subheader_format = wb.add_format({"bold": True, "align": "center"})
    
    cap_table_ws.write(0, 0, "Shareholders", header_format)
    
    for i, round_data in enumerate(rounds_data):
        round_name = round_data.get("round_name", f"Round {i+1}")
        round_col_start = col_offset + i*4
        
        # Round name spans across 4 columns
        cap_table_ws.merge_range(0, round_col_start, 0, round_col_start + 3, round_name, header_format)
        
        # Sub-headers for each round
        cap_table_ws.write(1, round_col_start, "Start (#)", subheader_format)
        cap_table_ws.write(1, round_col_start + 1, "New (#)", subheader_format)
        cap_table_ws.write(1, round_col_start + 2, "Total (#)", subheader_format)
        cap_table_ws.write(1, round_col_start + 3, "(%)", subheader_format)
    
    # Add stakeholder rows grouped by category
    current_row = 2  # Start after headers
    group_format = wb.add_format({"bold": True, "bg_color": "#E0E0E0", "border": 1})
    stakeholder_format = wb.add_format({"indent": 1})
    
    stakeholder_rows: list[int] = []
    for group_name, holders in grouped_shareholders.items():
        # Group header
        cap_table_ws.write(current_row, 0, group_name, group_format)
        current_row += 1
        
        # Stakeholder rows
        for holder in holders:
            holder_name = holder.get("holder_name", holder.get("holder_id", "Unknown"))
            cap_table_ws.write(current_row, 0, holder_name, stakeholder_format)
            
            if include_formulas:
                # For each round, create formulas
                for i, round_data in enumerate(rounds_data):
                    round_col_start = col_offset + i*4
                    round_name = round_data.get("round_name", f"Round {i+1}")
                    
                    if i == 0:
                        # First round: Start shares = shares from "Initial" round
                        cap_table_ws.write_formula(
                            current_row, round_col_start,
                            f'=SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Stakeholder], "{holder_name}", tbl_Issuances[Round], "Initial")'
                        )
                    else:
                        # Subsequent rounds: Start = previous round's total
                        prev_round_total_col = round_col_start - 2  # Total column of previous round
                        cap_table_ws.write_formula(
                            current_row, round_col_start,
                            f'={chr(65+prev_round_total_col)}{current_row+1}'
                        )
                    
                    # New shares from issuances for this specific round
                    cap_table_ws.write_formula(
                        current_row, round_col_start + 1,
                        f'=SUMIFS(tbl_Issuances[NewShares], tbl_Issuances[Stakeholder], "{holder_name}", tbl_Issuances[Round], "{round_name}")'
                    )
                    
                    # Total = Start + New
                    cap_table_ws.write_formula(
                        current_row, round_col_start + 2,
                        f'={chr(65+round_col_start)}{current_row+1}+{chr(65+round_col_start+1)}{current_row+1}'
                    )
                    # Percent set later once TOTAL row is known
            else:
                # Non-formula version
                total_shares = holder.get("total_shares", 0)
                for i in range(len(rounds_data)):
                    round_col_start = col_offset + i*4
                    cap_table_ws.write(current_row, round_col_start, total_shares)
                    cap_table_ws.write(current_row, round_col_start + 1, 0)
                    cap_table_ws.write(current_row, round_col_start + 2, total_shares)
                    cap_table_ws.write(current_row, round_col_start + 3, 0)  # Will be calculated
            # Track stakeholder row for percent backfill
            stakeholder_rows.append(current_row)
            
            current_row += 1
    
    # TOTAL row
    total_row = current_row
    cap_table_ws.write(total_row, 0, "TOTAL", group_format)
    
    if include_formulas:
        # Total formulas for each round
        for i in range(len(rounds_data)):
            round_col_start = col_offset + i*4
            cap_table_ws.write_formula(
                total_row, round_col_start,
                f'=SUM({chr(65+round_col_start)}3:{chr(65+round_col_start)}{total_row})'
            )
            cap_table_ws.write_formula(
                total_row, round_col_start + 1,
                f'=SUM({chr(65+round_col_start+1)}3:{chr(65+round_col_start+1)}{total_row})'
            )
            cap_table_ws.write_formula(
                total_row, round_col_start + 2,
                f'=SUM({chr(65+round_col_start+2)}3:{chr(65+round_col_start+2)}{total_row})'
            )
            # TOTAL row percentage is 1.0
            cap_table_ws.write(total_row, round_col_start + 3, 1.0)

        # Backfill percentage formulas for stakeholder rows using the TOTAL row per round
        for i in range(len(rounds_data)):
            round_col_start = col_offset + i*4
            total_col_letter = chr(65 + round_col_start + 2)
            total_row_excel = total_row + 1
            for r in stakeholder_rows:
                cap_table_ws.write_formula(
                    r, round_col_start + 3,
                    f'=IFERROR({total_col_letter}{r+1}/${total_col_letter}${total_row_excel},0)'
                )
    else:
        # Calculate totals manually
        total_shares = sum(h.get("total_shares", 0) for h in shareholders_data)
        for i in range(len(rounds_data)):
            round_col_start = col_offset + i*4
            cap_table_ws.write(total_row, round_col_start, total_shares)
            cap_table_ws.write(total_row, round_col_start + 1, 0)
            cap_table_ws.write(total_row, round_col_start + 2, total_shares)
            cap_table_ws.write(total_row, round_col_start + 3, 1.0)
    
    # Formatting
    cap_table_ws.freeze_panes(2, 1)  # Freeze first row and column
    
    # Auto-fit columns
    cap_table_ws.set_column(0, 0, 25)  # Shareholders column wider
    percent_format = wb.add_format({"num_format": "0.00%"})
    for i in range(len(rounds_data)):
        round_col_start = col_offset + i*4
        for j in range(4):
            cap_table_ws.set_column(round_col_start + j, round_col_start + j, 12)
        # Apply percent format to the (%) column of each round
        cap_table_ws.set_column(round_col_start + 3, round_col_start + 3, 12, percent_format)


def build_workbook(
    *,
    events_df: pd.DataFrame,
    snapshot_df: pd.DataFrame,
    include_formulas: bool = True,
    engine: Literal["xlsxwriter", "openpyxl", "auto"] = "xlsxwriter",
) -> bytes:
    """Build comprehensive cap table workbook with grouped stakeholders and XLOOKUP formulas."""
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine=engine) as xw:
        wb = xw.book
        
        # Extract data from events
        rounds_data, shareholders_data, issuances_data = _extract_cap_table_data(events_df)
        
        # Create main sheets
        _create_parameters_sheet(wb, rounds_data)
        _create_data_map_sheet(xw, shareholders_data, issuances_data)
        _create_cap_table_sheet(wb, rounds_data, shareholders_data, include_formulas)
        
        # Keep original data sheets
        _write_df_as_table(xw, "Events", events_df)
        _write_df_as_table(xw, "Snapshot", snapshot_df)
        
        # Audit sheet
        audit = wb.add_worksheet("Audit")
        if include_formulas:
            audit.write(0, 0, "Cap Table Audit")
            audit.write(0, 1, "Formula Parity Check")
            
            # Add audit checks for each round
            for i, round_data in enumerate(rounds_data):
                round_name = round_data.get("round_name", f"Round {i+1}")
                audit.write(i + 1, 0, f"{round_name} Total Check")
                audit.write_formula(
                    i + 1, 1,
                    f'=IF(ABS(SUM(tbl_Stakeholders[StartShares]) - SUM(tbl_Issuances[NewShares]))<1e-9,"OK","CHECK")'
                )
        
        # Format all sheets
        for ws_name in ["Events", "Snapshot", "Cap Table", "Parameters", "Data_Map", "Audit"]:
            if ws_name in wb.sheetnames:
                ws = wb.sheetnames[ws_name]
                ws.freeze_panes(1, 0)
    
    return buf.getvalue()