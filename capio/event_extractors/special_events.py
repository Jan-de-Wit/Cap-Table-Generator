"""Special event extractor for TenderOffer, ChangeOfControl, TGE, and Forfeiture events."""

from __future__ import annotations

from typing import Any, Dict, List

from .base import BaseEventExtractor


class SpecialEventExtractor(BaseEventExtractor):
    """Extract special events: TenderOffer, ChangeOfControl, TGE, Forfeiture."""
    
    def get_supported_event_types(self) -> List[str]:
        """Return supported event types."""
        return ["TenderOffer", "ChangeOfControl", "TokenGenerationEvent", "Forfeiture"]
    
    def extract(self) -> Dict[str, Any]:
        """Extract special event data from events."""
        tender_offers_data = []
        change_of_control_data = []
        token_generation_data = []
        forfeitures_data = []
        
        for event in self._parsed_events:
            event_type = event["event_type"]
            payload = event["payload"]
            
            if event_type == "TenderOffer":
                tender_offers_data.append({
                    "offer_price": self.safe_decimal(payload.get("offer_price", 0)),
                    "security_class": payload.get("security_class", ""),
                    "max_shares": self.safe_int(payload.get("max_shares", 0)),
                    "offer_period_start": payload.get("offer_period_start", ""),
                    "offer_period_end": payload.get("offer_period_end", ""),
                    "proration_factor": self.safe_decimal(payload.get("proration_factor", 1.0))
                })
            
            elif event_type == "ChangeOfControl":
                change_of_control_data.append({
                    "transaction_type": payload.get("transaction_type", ""),
                    "transaction_value": self.safe_decimal(payload.get("transaction_value", 0)),
                    "per_share_value": self.safe_decimal(payload.get("per_share_value", 0)),
                    "acquirer_name": payload.get("acquirer_name", ""),
                    "transaction_date": payload.get("transaction_date", ""),
                    "acceleration_triggers": payload.get("acceleration_triggers", [])
                })
            
            elif event_type == "TokenGenerationEvent":
                token_generation_data.append({
                    "token_name": payload.get("token_name", ""),
                    "total_supply": self.safe_decimal(payload.get("total_supply", 0)),
                    "token_price": self.safe_decimal(payload.get("token_price", 0)),
                    "token_symbol": payload.get("token_symbol", ""),
                    "vesting_schedule": payload.get("vesting_schedule", {}),
                    "utility_rights": payload.get("utility_rights", [])
                })
            
            elif event_type == "Forfeiture":
                forfeitures_data.append({
                    "holder": self.get_holder_name(payload),
                    "security_class": payload.get("security_class", ""),
                    "shares_forfeited": self.safe_int(payload.get("shares_forfeited", 0)),
                    "forfeiture_reason": payload.get("forfeiture_reason", ""),
                    "return_to_pool": payload.get("return_to_pool", False)
                })
        
        return {
            "tender_offers": tender_offers_data,
            "change_of_control": change_of_control_data,
            "token_generation": token_generation_data,
            "forfeitures": forfeitures_data
        }
