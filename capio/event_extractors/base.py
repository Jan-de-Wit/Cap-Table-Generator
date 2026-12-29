"""Base event extractor for common functionality."""

from __future__ import annotations

from abc import ABC, abstractmethod
from decimal import Decimal
from typing import Any, Dict, List

import pandas as pd


class BaseEventExtractor(ABC):
    """Base class for extracting data from events."""
    
    def __init__(self, events_df: pd.DataFrame):
        """Initialize with events DataFrame."""
        self.events_df = events_df
        self._parsed_events = self._parse_events()
    
    def _parse_events(self) -> List[Dict[str, Any]]:
        """Parse events from DataFrame."""
        events = []
        for _, row in self.events_df.iterrows():
            try:
                import json
                payload = json.loads(row.get("payload", "{}"))
            except (json.JSONDecodeError, TypeError):
                payload = {}
            
            events.append({
                "event_id": row.get("event_id", ""),
                "event_type": row.get("event_type", ""),
                "payload": payload,
                "created_at": row.get("created_at", ""),
                "created_by": row.get("created_by", ""),
                "event_clock_seq": row.get("event_clock_seq", 0)
            })
        return events
    
    @abstractmethod
    def get_supported_event_types(self) -> List[str]:
        """Return supported event types."""
        pass
    
    @abstractmethod
    def extract(self) -> Dict[str, Any]:
        """Extract data from events."""
        pass
    
    def safe_decimal(self, value: Any, default: Decimal = Decimal('0')) -> Decimal:
        """Safely convert value to decimal with default."""
        try:
            if value is None:
                return default
            if isinstance(value, Decimal):
                return value
            if isinstance(value, (int, float, str)):
                return Decimal(str(value))
            return default
        except (ValueError, TypeError, ArithmeticError):
            return default
    
    def safe_int(self, value: Any, default: int = 0) -> int:
        """Safely convert value to integer with default."""
        try:
            if value is None:
                return default
            if isinstance(value, (int, float, str)):
                return int(float(value))
            return default
        except (ValueError, TypeError):
            return default
    
    def get_holder_name(self, payload: Dict[str, Any]) -> str:
        """Extract holder name from payload."""
        return payload.get("holder_name") or payload.get("holder_id", "")