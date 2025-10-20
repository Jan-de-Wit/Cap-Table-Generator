"""Transfer event extractor for Transfer, Repurchase, and Redemption events."""

from __future__ import annotations

from typing import Any, Dict, List

from .base import BaseEventExtractor


class TransferExtractor(BaseEventExtractor):
    """Extract transfer-related events: Transfer, Repurchase, Redemption."""
    
    def get_supported_event_types(self) -> List[str]:
        """Return supported event types."""
        return ["Transfer", "Repurchase", "Redemption"]
    
    def extract(self) -> Dict[str, Any]:
        """Extract transfer data from events."""
        transfers_data = []
        repurchases_data = []
        redemptions_data = []
        
        for event in self._parsed_events:
            event_type = event["event_type"]
            payload = event["payload"]
            
            if event_type == "Transfer":
                transfers_data.append({
                    "from_holder": payload.get("from_holder", ""),
                    "to_holder": payload.get("to_holder", ""),
                    "security_class": payload.get("security_class", ""),
                    "shares_transferred": self.safe_int(payload.get("shares_transferred", 0)),
                    "transfer_price": self.safe_decimal(payload.get("transfer_price", 0)),
                    "transfer_type": payload.get("transfer_type", ""),
                    "restrictions": payload.get("restrictions", "")
                })
            
            elif event_type == "Repurchase":
                repurchases_data.append({
                    "holder": self.get_holder_name(payload),
                    "security_class": payload.get("security_class", ""),
                    "shares_repurchased": self.safe_int(payload.get("shares_repurchased", 0)),
                    "repurchase_price": self.safe_decimal(payload.get("repurchase_price", 0)),
                    "repurchase_reason": payload.get("repurchase_reason", ""),
                    "vesting_acceleration": payload.get("vesting_acceleration", False)
                })
            
            elif event_type == "Redemption":
                redemptions_data.append({
                    "holder": self.get_holder_name(payload),
                    "security_class": payload.get("security_class", ""),
                    "shares_redeemed": self.safe_int(payload.get("shares_redeemed", 0)),
                    "redemption_price": self.safe_decimal(payload.get("redemption_price", 0)),
                    "redemption_date": payload.get("redemption_date", ""),
                    "redemption_reason": payload.get("redemption_reason", "")
                })
        
        return {
            "transfers": transfers_data,
            "repurchases": repurchases_data,
            "redemptions": redemptions_data
        }
