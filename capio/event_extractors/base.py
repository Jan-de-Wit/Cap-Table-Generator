"""Base event extractor class with common functionality."""

from __future__ import annotations

import json
from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

import pandas as pd

from models.enums import EventType


class BaseEventExtractor(ABC):
    """Base class for extracting data from specific event types."""
    
    def __init__(self, events_df: pd.DataFrame):
        """Initialize extractor with events DataFrame."""
        self.events_df = events_df.copy()
        self._parsed_events: List[Dict[str, Any]] = []
        self._parse_events()
    
    def _parse_events(self) -> None:
        """Parse event payloads from DataFrame."""
        for _, event_row in self.events_df.iterrows():
            event_type = getattr(event_row.get("event_type"), "value", event_row.get("event_type"))
            
            if event_type in self.get_supported_event_types():
                # Parse payload - handle both dict and string representations
                payload = event_row.get("payload", {})
                if isinstance(payload, str):
                    try:
                        payload = json.loads(payload)
                    except (json.JSONDecodeError, TypeError):
                        payload = {}
                elif not isinstance(payload, dict):
                    payload = {}
                
                parsed_event = {
                    "event_id": event_row.get("event_id", ""),
                    "event_type": event_type,
                    "payload": payload,
                    "meta": event_row.get("meta", {}),
                    "event_clock_seq": event_row.get("event_clock_seq", 0),
                }
                self._parsed_events.append(parsed_event)
    
    @abstractmethod
    def get_supported_event_types(self) -> List[str]:
        """Return list of event types this extractor handles."""
        pass
    
    @abstractmethod
    def extract(self) -> Dict[str, Any]:
        """Extract and return structured data from events."""
        pass
    
    def validate(self) -> List[str]:
        """Validate extracted data and return list of validation errors."""
        errors = []
        # Override in subclasses for specific validation
        return errors
    
    def to_dataframe(self, data: Dict[str, Any]) -> pd.DataFrame:
        """Convert extracted data to DataFrame."""
        if not data:
            return pd.DataFrame()
        
        # Flatten nested data for DataFrame creation
        flattened_data = []
        for key, value in data.items():
            if isinstance(value, list):
                for item in value:
                    if isinstance(item, dict):
                        flattened_data.append(item)
                    else:
                        flattened_data.append({key: item})
            elif isinstance(value, dict):
                flattened_data.append(value)
            else:
                flattened_data.append({key: value})
        
        return pd.DataFrame(flattened_data)
    
    def get_holder_name(self, payload: Dict[str, Any]) -> str:
        """Extract holder name from payload with fallback to holder_id."""
        return payload.get("holder_name") or payload.get("holder_id", "Unknown Holder")
    
    def safe_decimal(self, value: Any, default: float = 0.0) -> float:
        """Safely convert value to decimal with default."""
        try:
            return float(value) if value is not None else default
        except (ValueError, TypeError):
            return default
    
    def safe_int(self, value: Any, default: int = 0) -> int:
        """Safely convert value to integer with default."""
        try:
            return int(value) if value is not None else default
        except (ValueError, TypeError):
            return default
