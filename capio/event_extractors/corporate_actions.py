"""Corporate action event extractor for Split, Rebase, and Merge events."""

from __future__ import annotations

from typing import Any, Dict, List

from .base import BaseEventExtractor


class CorporateActionExtractor(BaseEventExtractor):
    """Extract corporate action events: Split, Rebase, Merge."""
    
    def get_supported_event_types(self) -> List[str]:
        """Return supported event types."""
        return ["Split", "Rebase", "Merge"]
    
    def extract(self) -> Dict[str, Any]:
        """Extract corporate action data from events."""
        splits_data = []
        rebases_data = []
        merges_data = []
        
        for event in self._parsed_events:
            event_type = event["event_type"]
            payload = event["payload"]
            
            if event_type == "Split":
                splits_data.append({
                    "split_ratio": self.safe_decimal(payload.get("split_ratio", 1.0)),
                    "security_class": payload.get("security_class", ""),
                    "split_date": payload.get("split_date", ""),
                    "adjustment_factor": self.safe_decimal(payload.get("adjustment_factor", 1.0))
                })
            
            elif event_type == "Rebase":
                rebases_data.append({
                    "rebase_factor": self.safe_decimal(payload.get("rebase_factor", 1.0)),
                    "affected_security_classes": payload.get("affected_security_classes", []),
                    "rebase_reason": payload.get("rebase_reason", ""),
                    "price_adjustment": self.safe_decimal(payload.get("price_adjustment", 1.0))
                })
            
            elif event_type == "Merge":
                merges_data.append({
                    "from_security_class": payload.get("from_security_class", ""),
                    "to_security_class": payload.get("to_security_class", ""),
                    "merge_ratio": self.safe_decimal(payload.get("merge_ratio", 1.0)),
                    "merge_date": payload.get("merge_date", ""),
                    "merge_reason": payload.get("merge_reason", "")
                })
        
        return {
            "splits": splits_data,
            "rebases": rebases_data,
            "merges": merges_data
        }
