"""Holdings sheet builder for cap table workbook."""

from typing import Any, Dict, List
from .base import BaseSheetBuilder


class HoldingsBuilder(BaseSheetBuilder):
    """Builder for Holdings sheet."""

    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Holdings sheet with all sections."""
        worksheet = self.workbook.add_worksheet("Holdings")
        
        # Create all sections
        self._create_issuances_table(worksheet, data, include_formulas)
        self._create_equity_holdings(worksheet, data, include_formulas)
        self._create_options_holdings(worksheet, data, include_formulas)
        self._create_convertibles_holdings(worksheet, data, include_formulas)
        self._create_warrants_holdings(worksheet, data, include_formulas)
    
    def _create_issuances_table(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create issuances table for Cap Table formulas."""
        issuances_data = []
        
        # Get events DataFrame from data
        events_df = data.get('events_df')
        if events_df is not None and not events_df.empty:
            # Process all events from the DataFrame to create issuances
            for _, event_row in events_df.iterrows():
                event_type = event_row.get("event_type", "")
                payload = event_row.get("payload", {})
                
                # Handle payload - it might be a string or dict
                if isinstance(payload, str):
                    import json
                    try:
                        payload = json.loads(payload)
                    except (json.JSONDecodeError, TypeError):
                        payload = {}
                elif not isinstance(payload, dict):
                    payload = {}
                
                # Only include events that result in share issuances
                if event_type in ["SecurityIssue", "Exercise", "Conversion", "PoolIncrease"]:
                    holder_name = payload.get("holder_name") or payload.get("holder_id", "")
                    round_name = payload.get("round_name", "Unknown Round")
                    group = payload.get("group", "Other")
                    
                    # Determine shares, investment amount, and price based on event type
                    if event_type == "SecurityIssue":
                        security_class = payload.get("security_class", "")
                        if security_class in ["SAFE_PRE", "SAFE_POST", "NOTE", "CONVERTIBLE_EQUITY"]:
                            # Convertible instruments don't have shares until conversion
                            shares = 0
                            investment_amount = payload.get("investment_amount", 0)
                            price_per_share = 0  # No price until conversion
                            issuance_type = "SecurityIssue"
                        else:
                            # Equity securities
                            shares = payload.get("shares_issued", 0)
                            investment_amount = payload.get("investment_amount", 0)
                            price_per_share = payload.get("price_per_share", 0)
                            issuance_type = "SecurityIssue"
                    elif event_type == "Exercise":
                        shares = payload.get("shares_exercised", 0)
                        investment_amount = shares * payload.get("exercise_price", 0)
                        price_per_share = payload.get("exercise_price", 0)
                        issuance_type = "Exercise"
                        # Use security_class_to for Exercise (the resulting security)
                        security_class = payload.get("security_class_to", payload.get("security_class", ""))
                    elif event_type == "Conversion":
                        shares = 0  # Will be calculated from principal
                        investment_amount = payload.get("principal_amount", 0)
                        price_per_share = payload.get("conversion_price", 0)
                        issuance_type = "Conversion"
                        # Use security_class_to for Conversion (the resulting security)
                        security_class = payload.get("security_class_to", payload.get("security_class", ""))
                    elif event_type == "PoolIncrease":
                        shares = payload.get("shares_added", 0)
                        investment_amount = 0
                        price_per_share = 0
                        issuance_type = "PoolIncrease"
                        security_class = payload.get("security_class", "ESOP")
                    else:
                        continue
                    
                    issuances_data.append({
                        "Round": round_name,
                        "Holder": holder_name,
                        "Group": group,
                        "SecurityClass": security_class,
                        "Shares": shares,
                        "IssuanceType": issuance_type,
                        "InvestmentAmount": investment_amount,
                        "PricePerShare": price_per_share,
                        "NewShares": 0,  # Will be calculated by formula
                    })
        
        self.create_section(
            worksheet,
            "Issuances",
            issuances_data,
            ["Round", "Holder", "Group", "SecurityClass", "Shares", "IssuanceType", "InvestmentAmount", "PricePerShare", "NewShares"],
            table_name="tbl_Issuances",
            column_formats={
                "Shares": "shares",
                "InvestmentAmount": "currency",
                "PricePerShare": "currency",
                "NewShares": "shares"
            }
        )
        
        # Add formulas for NewShares calculation after table creation
        if include_formulas:
            # Calculate start_row based on the section structure
            start_row = self.current_row - len(issuances_data) - 3  # Go back to section title row
            self._add_issuances_formulas(worksheet, start_row, len(issuances_data))
    
    def _add_issuances_formulas(self, worksheet: Any, start_row: int, num_rows: int) -> None:
        """Add formulas to issuances table for NewShares calculation."""
        for i in range(num_rows):
            row = start_row + 2 + i  # +2 for section title and header row
            
            # NewShares formula: Event-type-specific calculation
            # Column D = SecurityClass, Column E = Shares, Column F = IssuanceType, Column G = InvestmentAmount, Column H = PricePerShare, Column I = NewShares
            formula = f'=IF(F{row}="SecurityIssue", IF(OR(D{row}="SAFE_PRE", D{row}="SAFE_POST", D{row}="NOTE", D{row}="CONVERTIBLE_EQUITY"), 0, IF(G{row}>0, ROUND(G{row}/H{row}, 0), E{row})), IF(F{row}="Exercise", E{row}, IF(F{row}="Conversion", IF(H{row}>0, ROUND(G{row}/H{row}, 0), 0), IF(OR(F{row}="Transfer", F{row}="Repurchase", F{row}="Redemption", F{row}="Forfeiture"), E{row}, IF(F{row}="PoolIncrease", E{row}, 0)))))'
            worksheet.write_formula(row - 1, 8, formula)  # Column I (NewShares)
    
    def _create_equity_holdings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create equity holdings section."""
        equity_data = []
        
        # Get unique holders from Transactions sheet data
        events_df = data.get('events_df')
        if events_df is not None and not events_df.empty:
            equity_holders = set()
            
            for _, event_row in events_df.iterrows():
                event_type = event_row.get("event_type", "")
                payload = event_row.get("payload", {})
                
                # Handle payload - it might be a string or dict
                if isinstance(payload, str):
                    import json
                    try:
                        payload = json.loads(payload)
                    except (json.JSONDecodeError, TypeError):
                        payload = {}
                elif not isinstance(payload, dict):
                    payload = {}
                
                # Only include equity securities
                security_class = payload.get("security_class", "")
                if security_class in ["COMMON", "PREFERRED"]:
                    holder_name = payload.get("holder_name") or payload.get("holder_id", "")
                    if holder_name:
                        equity_holders.add((holder_name, security_class, payload.get("group", "Other")))
            
            # Create equity data for each unique holder
            for holder_name, security_class, group in equity_holders:
                equity_data.append({
                    "Holder": holder_name,
                    "Group": group,
                    "Security Class": security_class,
                    "Shares": 0,  # Will be calculated by formula
                    "Cost Basis": 0,  # Will be calculated by formula
                    "Current Value": 0,  # Will be calculated by formula
                    "% Ownership": 0  # Will be calculated by formula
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
                "% Ownership": "percentage"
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
            
            # Shares formula: Sum from Transactions for equity securities
            holder_cell = f'A{row}'
            security_class_cell = f'C{row}'
            worksheet.write_formula(row - 1, 3, f'=SUMIFS(Transactions!tbl_Transactions_All[Shares], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[SecurityClass], {security_class_cell})')
            
            # Cost Basis formula: Sum investment amounts for this holder
            worksheet.write_formula(row - 1, 4, f'=SUMIFS(Transactions!tbl_Transactions_All[InvestmentAmount], Transactions!tbl_Transactions_All[Holder], {holder_cell})')
            
            # Current Value formula: Shares * current price (placeholder)
            worksheet.write_formula(row - 1, 5, f'=D{row} * 0')  # Placeholder for current valuation
            
            # % Ownership formula: Individual shares / Total shares
            worksheet.write_formula(row - 1, 6, f'=IF(SUM(tbl_EquityHoldings[Shares]) > 0, D{row} / SUM(tbl_EquityHoldings[Shares]), 0)')
    
    def _create_options_holdings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create options holdings section."""
        options_data = []
        
        # Get unique holders from Transactions sheet data
        events_df = data.get('events_df')
        if events_df is not None and not events_df.empty:
            options_holders = set()
            
            for _, event_row in events_df.iterrows():
                event_type = event_row.get("event_type", "")
                payload = event_row.get("payload", {})
                
                # Handle payload - it might be a string or dict
                if isinstance(payload, str):
                    import json
                    try:
                        payload = json.loads(payload)
                    except (json.JSONDecodeError, TypeError):
                        payload = {}
                elif not isinstance(payload, dict):
                    payload = {}
                
                # Only include option securities
                security_class = payload.get("security_class", "")
                if security_class in ["OPTION_ISO", "OPTION_NSO", "RSA", "RSU"]:
                    holder_name = payload.get("holder_name") or payload.get("holder_id", "")
                    if holder_name:
                        options_holders.add((holder_name, security_class, payload.get("group", "Other")))
            
            # Create options data for each unique holder
            for holder_name, security_class, group in options_holders:
                options_data.append({
                    "Holder": holder_name,
                    "Group": group,
                    "Security Class": security_class,
                    "Total Shares": 0,  # Will be calculated by formula
                    "Vested Shares": 0,  # Will be calculated by formula
                    "Unvested Shares": 0,  # Will be calculated by formula
                    "Strike Price": 0,  # Will be calculated by formula
                    "Exercise Status": "Unexercised"  # Will be calculated by formula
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
            start_row = self.current_row - len(options_data) - 3
            self._add_options_formulas(worksheet, start_row, len(options_data))
    
    def _add_options_formulas(self, worksheet: Any, start_row: int, num_rows: int) -> None:
        """Add formulas to options holdings table."""
        for i in range(num_rows):
            row = start_row + 2 + i  # +2 for section title and header row
            
            # Total Shares formula: Sum from Transactions for option securities
            holder_cell = f'A{row}'
            security_class_cell = f'C{row}'
            worksheet.write_formula(row - 1, 3, f'=SUMIFS(Transactions!tbl_Transactions_All[Shares], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[SecurityClass], {security_class_cell})')
            
            # Vested Shares formula: Sum exercised shares
            worksheet.write_formula(row - 1, 4, f'=SUMIFS(Transactions!tbl_Transactions_All[Shares], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[Event Type], "Exercise")')
            
            # Unvested Shares formula: Total - Vested
            worksheet.write_formula(row - 1, 5, f'=D{row} - E{row}')
            
            # Strike Price formula: Average price from Transactions
            worksheet.write_formula(row - 1, 6, f'=AVERAGEIFS(Transactions!tbl_Transactions_All[Price], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[SecurityClass], {security_class_cell})')
    
    def _create_convertibles_holdings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create convertible instruments holdings section."""
        convertibles_data = []
        
        # Get unique holders from Transactions sheet data
        events_df = data.get('events_df')
        if events_df is not None and not events_df.empty:
            convertible_holders = set()
            
            for _, event_row in events_df.iterrows():
                event_type = event_row.get("event_type", "")
                payload = event_row.get("payload", {})
                
                # Handle payload - it might be a string or dict
                if isinstance(payload, str):
                    import json
                    try:
                        payload = json.loads(payload)
                    except (json.JSONDecodeError, TypeError):
                        payload = {}
                elif not isinstance(payload, dict):
                    payload = {}
                
                # Only include convertible securities
                security_class = payload.get("security_class", "")
                if security_class in ["SAFE_PRE", "SAFE_POST", "NOTE", "CONVERTIBLE_EQUITY"]:
                    holder_name = payload.get("holder_name") or payload.get("holder_id", "")
                    if holder_name:
                        convertible_holders.add((holder_name, security_class, payload.get("group", "Other")))
            
            # Create convertible data for each unique holder
            for holder_name, instrument_type, group in convertible_holders:
                convertibles_data.append({
                    "Holder": holder_name,
                    "Instrument Type": instrument_type,
                    "Principal": 0,  # Will be calculated by formula
                    "Interest Rate": 0,  # Will be calculated by formula
                    "Maturity Date": "",  # Will be calculated by formula
                    "Cap": 0,  # Will be calculated by formula
                    "Discount": 0  # Will be calculated by formula
                })
        
        # Create the table first
        self.create_section(
            worksheet,
            "Convertible Instruments",
            convertibles_data,
            ["Holder", "Instrument Type", "Principal", "Interest Rate", "Maturity Date", "Cap", "Discount"],
            table_name="tbl_ConvertiblesHoldings",
            column_formats={
                "Principal": "currency",
                "Interest Rate": "percentage",
                "Cap": "currency",
                "Discount": "percentage"
            }
        )
        
        # Add formulas after table creation
        if include_formulas:
            start_row = self.current_row - len(convertibles_data) - 3
            self._add_convertibles_formulas(worksheet, start_row, len(convertibles_data))
    
    def _add_convertibles_formulas(self, worksheet: Any, start_row: int, num_rows: int) -> None:
        """Add formulas to convertible instruments holdings table."""
        for i in range(num_rows):
            row = start_row + 2 + i  # +2 for section title and header row
            
            # Principal formula: Sum investment amounts for convertible instruments
            holder_cell = f'A{row}'
            instrument_type_cell = f'B{row}'
            worksheet.write_formula(row - 1, 2, f'=SUMIFS(Transactions!tbl_Transactions_All[InvestmentAmount], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[SecurityClass], {instrument_type_cell})')
            
            # Interest Rate formula: Average interest rate from Transactions
            worksheet.write_formula(row - 1, 3, f'=AVERAGEIFS(Transactions!tbl_Transactions_All[InterestRate], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[SecurityClass], {instrument_type_cell})')
            
            # Maturity Date formula: Latest maturity date
            worksheet.write_formula(row - 1, 4, f'=MAXIFS(Transactions!tbl_Transactions_All[MaturityDate], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[SecurityClass], {instrument_type_cell})')
            
            # Cap formula: Average cap from Transactions
            worksheet.write_formula(row - 1, 5, f'=AVERAGEIFS(Transactions!tbl_Transactions_All[ValuationCap], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[SecurityClass], {instrument_type_cell})')
            
            # Discount formula: Average discount from Transactions
            worksheet.write_formula(row - 1, 6, f'=AVERAGEIFS(Transactions!tbl_Transactions_All[DiscountPercentage], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[SecurityClass], {instrument_type_cell})')
    
    def _create_warrants_holdings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create warrants holdings section."""
        warrants_data = []
        
        # Get unique holders from Transactions sheet data
        events_df = data.get('events_df')
        if events_df is not None and not events_df.empty:
            warrant_holders = set()
            
            for _, event_row in events_df.iterrows():
                event_type = event_row.get("event_type", "")
                payload = event_row.get("payload", {})
                
                # Handle payload - it might be a string or dict
                if isinstance(payload, str):
                    import json
                    try:
                        payload = json.loads(payload)
                    except (json.JSONDecodeError, TypeError):
                        payload = {}
                elif not isinstance(payload, dict):
                    payload = {}
                
                # Only include warrant securities
                security_class = payload.get("security_class", "")
                if security_class in ["WARRANT"]:
                    holder_name = payload.get("holder_name") or payload.get("holder_id", "")
                    if holder_name:
                        warrant_holders.add((holder_name, payload.get("group", "Other")))
            
            # Create warrant data for each unique holder
            for holder_name, group in warrant_holders:
                warrants_data.append({
                    "Holder": holder_name,
                    "Group": group,
                    "Warrant Shares": 0,  # Will be calculated by formula
                    "Exercised": 0,  # Will be calculated by formula
                    "Outstanding": 0,  # Will be calculated by formula
                    "Exercise Price": 0,  # Will be calculated by formula
                    "Expiration Date": ""  # Will be calculated by formula
                })
        
        # Create the table first
        self.create_section(
            worksheet,
            "Warrants Holdings",
            warrants_data,
            ["Holder", "Group", "Warrant Shares", "Exercised", "Outstanding", "Exercise Price", "Expiration Date"],
            table_name="tbl_WarrantsHoldings",
            column_formats={
                "Warrant Shares": "shares",
                "Exercised": "shares",
                "Outstanding": "shares",
                "Exercise Price": "currency"
            }
        )
        
        # Add formulas after table creation
        if include_formulas:
            start_row = self.current_row - len(warrants_data) - 3
            self._add_warrants_formulas(worksheet, start_row, len(warrants_data))
    
    def _add_warrants_formulas(self, worksheet: Any, start_row: int, num_rows: int) -> None:
        """Add formulas to warrants holdings table."""
        for i in range(num_rows):
            row = start_row + 2 + i  # +2 for section title and header row
            
            # Warrant Shares formula: Sum from Transactions for warrant securities
            holder_cell = f'A{row}'
            worksheet.write_formula(row - 1, 2, f'=SUMIFS(Transactions!tbl_Transactions_All[Shares], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[SecurityClass], "WARRANT")')
            
            # Exercised formula: Sum exercised shares
            worksheet.write_formula(row - 1, 3, f'=SUMIFS(Transactions!tbl_Transactions_All[Shares], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[Event Type], "Exercise")')
            
            # Outstanding formula: Total - Exercised
            worksheet.write_formula(row - 1, 4, f'=C{row} - D{row}')
            
            # Exercise Price formula: Average exercise price from Transactions
            worksheet.write_formula(row - 1, 5, f'=AVERAGEIFS(Transactions!tbl_Transactions_All[Price], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[SecurityClass], "WARRANT")')
            
            # Expiration Date formula: Latest expiration date
            worksheet.write_formula(row - 1, 6, f'=MAXIFS(Transactions!tbl_Transactions_All[ExpirationDate], Transactions!tbl_Transactions_All[Holder], {holder_cell}, Transactions!tbl_Transactions_All[SecurityClass], "WARRANT")')

