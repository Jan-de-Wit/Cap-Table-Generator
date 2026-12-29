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
        anti_dilution_adjustments = []
        
        # Sort events chronologically for proper anti-dilution processing
        sorted_events = sorted(self._parsed_events, key=lambda x: (x.get("event_clock_seq", 0), x.get("event_id", "")))
        
        for event in sorted_events:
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
                conversion_data = {
                    "holder": self.get_holder_name(payload),
                    "security_class_from": payload.get("security_class_from", ""),
                    "security_class_to": payload.get("security_class_to", ""),
                    "conversion_price": self.safe_decimal(payload.get("conversion_price", 0)),
                    "conversion_ratio": self.safe_decimal(payload.get("conversion_ratio", 1.0)),
                    "accrued_interest": self.safe_decimal(payload.get("accrued_interest", 0)),
                    "conversion_triggers": payload.get("conversion_triggers", []),
                    "original_shares": self.safe_decimal(payload.get("original_shares", 0)),
                    "adjusted_shares": self.safe_decimal(payload.get("adjusted_shares", 0)),
                    "anti_dilution_type": payload.get("anti_dilution_type", "broad_based_weighted_average")
                }
                conversions_data.append(conversion_data)
                
                # Calculate anti-dilution adjustment if applicable
                if payload.get("anti_dilution_applied", False):
                    anti_dilution_adjustments.append({
                        "holder": conversion_data["holder"],
                        "security_class": conversion_data["security_class_from"],
                        "old_conversion_price": self.safe_decimal(payload.get("old_conversion_price", 0)),
                        "new_conversion_price": conversion_data["conversion_price"],
                        "original_shares": conversion_data["original_shares"],
                        "adjusted_shares": conversion_data["adjusted_shares"],
                        "adjustment_factor": self.safe_decimal(payload.get("adjustment_factor", 1.0)),
                        "anti_dilution_type": conversion_data["anti_dilution_type"]
                    })
        
        return {
            "notes": notes_data,
            "safes": safes_data,
            "conversions": conversions_data,
            "anti_dilution_adjustments": anti_dilution_adjustments
        }
