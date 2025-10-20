"""Conversion event extractor for Conversion events and convertible instruments."""

from __future__ import annotations

from typing import Any, Dict, List

from .base import BaseEventExtractor


class ConversionExtractor(BaseEventExtractor):
    """Extract conversion-related events and convertible instruments."""
    
    def get_supported_event_types(self) -> List[str]:
        """Return supported event types."""
        return ["SecurityIssue", "Conversion"]
    
    def extract(self) -> Dict[str, Any]:
        """Extract conversion data from events."""
        notes_data = []
        safes_data = []
        conversions_data = []
        
        for event in self._parsed_events:
            event_type = event["event_type"]
            payload = event["payload"]
            
            if event_type == "SecurityIssue":
                security_class = payload.get("security_class", "")
                
                if security_class == "NOTE":
                    notes_data.append({
                        "holder": self.get_holder_name(payload),
                        "principal": self.safe_decimal(payload.get("principal_amount", 0)),
                        "interest": self.safe_decimal(payload.get("interest_rate", 0)),
                        "maturity_date": payload.get("maturity_date", ""),
                        "cap": self.safe_decimal(payload.get("valuation_cap", 0)),
                        "discount": self.safe_decimal(payload.get("discount_percentage", 0)) / 100 if payload.get("discount_percentage") else 0,
                        "conversion_triggers": payload.get("conversion_triggers", [])
                    })
                
                elif security_class in ["SAFE_PRE", "SAFE_POST"]:
                    safes_data.append({
                        "holder": self.get_holder_name(payload),
                        "amount": self.safe_decimal(payload.get("investment_amount", 0)),
                        "cap": self.safe_decimal(payload.get("valuation_cap", 0)),
                        "discount": self.safe_decimal(payload.get("discount_percentage", 0)) / 100 if payload.get("discount_percentage") else 0,
                        "is_mfn": payload.get("most_favored_nation", False),
                        "is_post_money": security_class == "SAFE_POST",
                        "conversion_triggers": payload.get("conversion_triggers", [])
                    })
            
            elif event_type == "Conversion":
                conversions_data.append({
                    "holder": self.get_holder_name(payload),
                    "security_class_from": payload.get("security_class_from", ""),
                    "security_class_to": payload.get("security_class_to", ""),
                    "conversion_price": self.safe_decimal(payload.get("conversion_price", 0)),
                    "conversion_ratio": self.safe_decimal(payload.get("conversion_ratio", 1.0)),
                    "accrued_interest": self.safe_decimal(payload.get("accrued_interest", 0)),
                    "conversion_triggers": payload.get("conversion_triggers", [])
                })
        
        return {
            "notes": notes_data,
            "safes": safes_data,
            "conversions": conversions_data
        }
