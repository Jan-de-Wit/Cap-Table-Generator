"""Comprehensive validation and error handling for cap table processing."""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Dict, List, Optional, Tuple

import pandas as pd

from models.enums import EventType, SecurityType


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class CapTableValidator:
    """Comprehensive validator for cap table data and events."""
    
    def __init__(self):
        self.errors: List[str] = []
        self.warnings: List[str] = []
    
    def validate_events_dataframe(self, events_df: pd.DataFrame) -> Tuple[bool, List[str]]:
        """Validate events DataFrame structure and content."""
        self.errors = []
        
        # Check required columns
        required_columns = ['event_id', 'event_type', 'payload', 'created_at']
        missing_columns = [col for col in required_columns if col not in events_df.columns]
        if missing_columns:
            self.errors.append(f"Missing required columns: {missing_columns}")
        
        # Check for empty DataFrame
        if events_df.empty:
            self.errors.append("Events DataFrame is empty")
            return False, self.errors
        
        # Validate each event
        for idx, row in events_df.iterrows():
            self._validate_event_row(idx, row)
        
        return len(self.errors) == 0, self.errors
    
    def _validate_event_row(self, idx: int, row: pd.Series) -> None:
        """Validate individual event row."""
        # Check event_id
        if pd.isna(row.get('event_id')) or not row.get('event_id'):
            self.errors.append(f"Row {idx}: Missing or empty event_id")
        
        # Check event_type
        event_type = row.get('event_type')
        if pd.isna(event_type) or not event_type:
            self.errors.append(f"Row {idx}: Missing or empty event_type")
        elif event_type not in [e.value for e in EventType]:
            self.errors.append(f"Row {idx}: Invalid event_type '{event_type}'")
        
        # Check payload
        payload = row.get('payload')
        if pd.isna(payload):
            self.errors.append(f"Row {idx}: Missing payload")
        else:
            self._validate_event_payload(idx, event_type, payload)
    
    def _validate_event_payload(self, idx: int, event_type: str, payload: Any) -> None:
        """Validate event payload based on event type."""
        if isinstance(payload, str):
            try:
                import json
                payload = json.loads(payload)
            except json.JSONDecodeError:
                self.errors.append(f"Row {idx}: Invalid JSON in payload")
                return
        
        if not isinstance(payload, dict):
            self.errors.append(f"Row {idx}: Payload must be a dictionary")
            return
        
        # Event-specific validation
        if event_type == "RoundClose":
            self._validate_round_close_payload(idx, payload)
        elif event_type == "SecurityIssue":
            self._validate_security_issue_payload(idx, payload)
        elif event_type == "Exercise":
            self._validate_exercise_payload(idx, payload)
        elif event_type == "Conversion":
            self._validate_conversion_payload(idx, payload)
        elif event_type == "Transfer":
            self._validate_transfer_payload(idx, payload)
        elif event_type == "PoolIncrease":
            self._validate_pool_increase_payload(idx, payload)
    
    def _validate_round_close_payload(self, idx: int, payload: Dict[str, Any]) -> None:
        """Validate RoundClose event payload."""
        required_fields = ['round_name', 'pre_money_valuation', 'new_money', 'post_money_valuation', 'price_per_share']
        
        for field in required_fields:
            if field not in payload:
                self.errors.append(f"Row {idx}: RoundClose missing required field '{field}'")
            elif field in ['pre_money_valuation', 'new_money', 'post_money_valuation', 'price_per_share']:
                try:
                    value = Decimal(str(payload[field]))
                    if value < 0:
                        self.errors.append(f"Row {idx}: {field} must be non-negative, got {value}")
                except (ValueError, TypeError):
                    self.errors.append(f"Row {idx}: {field} must be a valid number, got {payload[field]}")
        
        # Validate post_money = pre_money + new_money
        if all(field in payload for field in required_fields):
            try:
                pre_money = Decimal(str(payload['pre_money_valuation']))
                new_money = Decimal(str(payload['new_money']))
                post_money = Decimal(str(payload['post_money_valuation']))
                
                if abs(post_money - (pre_money + new_money)) > Decimal('0.01'):
                    self.errors.append(f"Row {idx}: post_money_valuation ({post_money}) != pre_money_valuation ({pre_money}) + new_money ({new_money})")
            except (ValueError, TypeError):
                pass  # Already caught above
    
    def _validate_security_issue_payload(self, idx: int, payload: Dict[str, Any]) -> None:
        """Validate SecurityIssue event payload."""
        # Check for either holder_id or holder_name
        if 'holder_id' not in payload and 'holder_name' not in payload:
            self.errors.append(f"Row {idx}: SecurityIssue missing required field 'holder_id' or 'holder_name'")
        
        # Validate security_class
        if 'security_class' in payload:
            security_class = payload['security_class']
            if security_class not in [s.value for s in SecurityType]:
                self.errors.append(f"Row {idx}: Invalid security_class '{security_class}'")
        
        # Validate financial fields
        financial_fields = ['investment_amount', 'price_per_share', 'shares_issued']
        for field in financial_fields:
            if field in payload:
                try:
                    value = Decimal(str(payload[field]))
                    if value < 0:
                        self.errors.append(f"Row {idx}: {field} must be non-negative, got {value}")
                except (ValueError, TypeError):
                    self.errors.append(f"Row {idx}: {field} must be a valid number, got {payload[field]}")
    
    def _validate_exercise_payload(self, idx: int, payload: Dict[str, Any]) -> None:
        """Validate Exercise event payload."""
        # Check for either holder_id or holder_name
        if 'holder_id' not in payload and 'holder_name' not in payload:
            self.errors.append(f"Row {idx}: Exercise missing required field 'holder_id' or 'holder_name'")
        
        # Check for either security_class or security_class_from
        if 'security_class' not in payload and 'security_class_from' not in payload:
            self.errors.append(f"Row {idx}: Exercise missing required field 'security_class' or 'security_class_from'")
        
        required_fields = ['shares_exercised', 'exercise_price']
        for field in required_fields:
            if field not in payload:
                self.errors.append(f"Row {idx}: Exercise missing required field '{field}'")
            else:
                try:
                    value = Decimal(str(payload[field]))
                    if value <= 0:
                        self.errors.append(f"Row {idx}: {field} must be positive, got {value}")
                except (ValueError, TypeError):
                    self.errors.append(f"Row {idx}: {field} must be a valid number, got {payload[field]}")
    
    def _validate_conversion_payload(self, idx: int, payload: Dict[str, Any]) -> None:
        """Validate Conversion event payload."""
        # Check for either holder_id or holder_name
        if 'holder_id' not in payload and 'holder_name' not in payload:
            self.errors.append(f"Row {idx}: Conversion missing required field 'holder_id' or 'holder_name'")
        
        required_fields = ['security_class_from', 'security_class_to', 'conversion_price']
        for field in required_fields:
            if field not in payload:
                self.errors.append(f"Row {idx}: Conversion missing required field '{field}'")
            elif field == 'conversion_price':
                try:
                    value = Decimal(str(payload[field]))
                    if value <= 0:
                        self.errors.append(f"Row {idx}: {field} must be positive, got {value}")
                except (ValueError, TypeError):
                    self.errors.append(f"Row {idx}: {field} must be a valid number, got {payload[field]}")
    
    def _validate_transfer_payload(self, idx: int, payload: Dict[str, Any]) -> None:
        """Validate Transfer event payload."""
        required_fields = ['from_holder', 'to_holder', 'security_class', 'shares_transferred']
        
        for field in required_fields:
            if field not in payload:
                self.errors.append(f"Row {idx}: Transfer missing required field '{field}'")
            elif field == 'shares_transferred':
                try:
                    value = Decimal(str(payload[field]))
                    if value <= 0:
                        self.errors.append(f"Row {idx}: {field} must be positive, got {value}")
                except (ValueError, TypeError):
                    self.errors.append(f"Row {idx}: {field} must be a valid number, got {payload[field]}")
    
    def _validate_pool_increase_payload(self, idx: int, payload: Dict[str, Any]) -> None:
        """Validate PoolIncrease event payload."""
        required_fields = ['shares_added']
        
        for field in required_fields:
            if field not in payload:
                self.errors.append(f"Row {idx}: PoolIncrease missing required field '{field}'")
            else:
                try:
                    value = Decimal(str(payload[field]))
                    if value <= 0:
                        self.errors.append(f"Row {idx}: {field} must be positive, got {value}")
                except (ValueError, TypeError):
                    self.errors.append(f"Row {idx}: {field} must be a valid number, got {payload[field]}")
    
    def validate_cap_table_consistency(self, data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """Validate cap table data consistency."""
        self.errors = []
        
        # Check that total shares are consistent
        shareholders = data.get('shareholders', [])
        if shareholders:
            total_shares = sum(Decimal(str(h.get('total_shares', 0))) for h in shareholders)
            if total_shares <= 0:
                self.errors.append("Total shares must be positive")
        
        # Check that ownership percentages sum to 1.0
        ownership_pcts = [Decimal(str(h.get('ownership_pct', 0))) for h in shareholders if 'ownership_pct' in h]
        if ownership_pcts:
            total_ownership = sum(ownership_pcts)
            if abs(total_ownership - Decimal('1.0')) > Decimal('0.001'):
                self.errors.append(f"Ownership percentages sum to {total_ownership}, should be 1.0")
        
        return len(self.errors) == 0, self.errors


def validate_events(events_df: pd.DataFrame) -> Tuple[bool, List[str]]:
    """Convenience function to validate events DataFrame."""
    validator = CapTableValidator()
    return validator.validate_events_dataframe(events_df)


def validate_cap_table_data(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """Convenience function to validate cap table data."""
    validator = CapTableValidator()
    return validator.validate_cap_table_consistency(data)
