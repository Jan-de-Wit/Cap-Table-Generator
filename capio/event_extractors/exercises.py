"""Exercise event extractor for Exercise events."""

from __future__ import annotations

from typing import Any, Dict, List

from .base import BaseEventExtractor


class ExerciseExtractor(BaseEventExtractor):
    """Extract exercise-related events."""
    
    def get_supported_event_types(self) -> List[str]:
        """Return supported event types."""
        return ["Exercise"]
    
    def extract(self) -> Dict[str, Any]:
        """Extract exercise data from events."""
        exercises_data = []
        
        for event in self._parsed_events:
            event_type = event["event_type"]
            payload = event["payload"]
            
            if event_type == "Exercise":
                exercises_data.append({
                    "holder": self.get_holder_name(payload),
                    "security_class": payload.get("security_class", ""),
                    "shares_exercised": self.safe_int(payload.get("shares_exercised", 0)),
                    "exercise_price": self.safe_decimal(payload.get("exercise_price", 0)),
                    "exercise_date": payload.get("exercise_date", ""),
                    "net_exercise": payload.get("net_exercise", False),
                    "tax_withholding_shares": self.safe_int(payload.get("tax_withholding_shares", 0))
                })
        
        return {
            "exercises": exercises_data
        }
