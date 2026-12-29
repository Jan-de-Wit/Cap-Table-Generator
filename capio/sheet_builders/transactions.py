"""Transactions sheet builder for comprehensive event log."""

from __future__ import annotations

from typing import Any, Dict, List

import pandas as pd

from .base import BaseSheetBuilder


class TransactionsBuilder(BaseSheetBuilder):
    """Build Transactions sheet with complete chronological event log."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Transactions sheet."""
        worksheet = self.workbook.add_worksheet("Transactions")
        
        # Create comprehensive transaction log
        transactions_data = self._build_transactions_data(data)
        
        columns = [
            "Event ID", "Timestamp", "Event Type", "Holder", "SecurityClass",
            "Shares", "Price", "InvestmentAmount", "Notes", "Round"
        ]
        
        self.create_section(
            worksheet,
            "Transaction Log - All Events",
            transactions_data,
            columns,
            table_name="tbl_Transactions_All",
            column_formats={
                "Shares": "shares",
                "Price": "currency",
                "InvestmentAmount": "currency"
            }
        )
        
        # Add summary by event type
        self._add_event_type_summary(worksheet, transactions_data)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _build_transactions_data(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Build comprehensive transactions data from all event types."""
        transactions = []
        
        # Get events DataFrame from data
        events_df = data.get('events_df')
        if events_df is None or events_df.empty:
            return transactions
        
        # Process all events from the DataFrame
        for _, event_row in events_df.iterrows():
            event_type = event_row.get("event_type", "")
            
            # Get payload - it's already a dictionary from get_events
            payload = event_row.get("payload", {})
            if isinstance(payload, str):
                # If it's a string, parse it as JSON
                import json
                try:
                    payload = json.loads(payload)
                except (json.JSONDecodeError, TypeError):
                    payload = {}
            
            transaction = {
                "Event ID": event_row.get("event_id", ""),
                "Timestamp": event_row.get("created_at", ""),
                "Event Type": event_type,
                "Holder": self._get_holder_name(payload),
                "SecurityClass": payload.get("security_class", ""),
                "Shares": self._get_quantity(payload, event_type),
                "Price": self._get_price(payload, event_type),
                "InvestmentAmount": self._get_total_value(payload, event_type),
                "Notes": self._get_notes(payload, event_type),
                "Round": payload.get("round_name", "")
            }
            transactions.append(transaction)
        
        return transactions
    
    def _get_holder_name(self, payload: Dict[str, Any]) -> str:
        """Extract holder name from payload."""
        return payload.get("holder_name") or payload.get("holder_id", "")
    
    def _get_quantity(self, payload: Dict[str, Any], event_type: str) -> int:
        """Get quantity based on event type."""
        quantity_fields = {
            "SecurityIssue": "shares_issued",
            "Exercise": "shares_exercised",
            "Transfer": "shares_transferred",
            "Repurchase": "shares_repurchased",
            "Redemption": "shares_redeemed",
            "PoolIncrease": "shares_added",
            "Forfeiture": "shares_forfeited"
        }
        
        field = quantity_fields.get(event_type)
        return payload.get(field, 0) if field else 0
    
    def _get_price(self, payload: Dict[str, Any], event_type: str) -> float:
        """Get price based on event type."""
        price_fields = {
            "SecurityIssue": "price_per_share",
            "Exercise": "exercise_price",
            "Transfer": "transfer_price",
            "Repurchase": "repurchase_price",
            "Redemption": "redemption_price",
            "TenderOffer": "offer_price"
        }
        
        field = price_fields.get(event_type)
        return payload.get(field, 0.0) if field else 0.0
    
    def _get_total_value(self, payload: Dict[str, Any], event_type: str) -> float:
        """Calculate total value."""
        # For SecurityIssue, use investment_amount directly
        if event_type == "SecurityIssue":
            return payload.get("investment_amount", 0.0)
        
        # For other events, calculate quantity * price
        quantity = self._get_quantity(payload, event_type)
        price = self._get_price(payload, event_type)
        return quantity * price if quantity and price else 0.0
    
    def _get_notes(self, payload: Dict[str, Any], event_type: str) -> str:
        """Get notes based on event type."""
        note_fields = {
            "Transfer": "transfer_type",
            "Repurchase": "repurchase_reason",
            "Redemption": "redemption_reason",
            "Forfeiture": "forfeiture_reason",
            "Split": "split_ratio",
            "Merge": "merge_reason"
        }
        
        field = note_fields.get(event_type)
        return str(payload.get(field, "")) if field else ""
    
    def _add_event_type_summary(self, worksheet: Any, transactions_data: List[Dict[str, Any]]) -> None:
        """Add summary by event type."""
        # Count events by type
        event_counts = {}
        for transaction in transactions_data:
            event_type = transaction["Event Type"]
            event_counts[event_type] = event_counts.get(event_type, 0) + 1
        
        summary_data = [
            {"Event Type": event_type, "Count": count}
            for event_type, count in sorted(event_counts.items())
        ]
        
        self.create_section(
            worksheet,
            "Event Type Summary",
            summary_data,
            ["Event Type", "Count"],
            table_name="tbl_EventTypeSummary",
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
        integer_format = create_formatted_cell(self.workbook, "integer")
        
        # Set column widths with proper formatting
        worksheet.set_column(0, 0, 15)  # Event ID
        worksheet.set_column(1, 1, 20)  # Timestamp
        worksheet.set_column(2, 2, 15)  # Event Type
        worksheet.set_column(3, 3, 25)  # Holder
        worksheet.set_column(4, 4, 15)  # Security Class
        worksheet.set_column(5, 5, 12, shares_format)  # Quantity - shares format
        worksheet.set_column(6, 6, 12, currency_format)  # Price - currency format
        worksheet.set_column(7, 7, 15, currency_format)  # Total Value - currency format
        worksheet.set_column(8, 8, 20)  # Notes
        worksheet.set_column(9, 9, 12)  # Round
