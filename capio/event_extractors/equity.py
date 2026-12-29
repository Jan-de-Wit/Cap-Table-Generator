"""Equity event extractor for RoundClose, SecurityIssue, and PoolIncrease events."""

from __future__ import annotations

from typing import Any, Dict, List

from .base import BaseEventExtractor


class EquityExtractor(BaseEventExtractor):
    """Extract equity-related events: RoundClose, SecurityIssue, PoolIncrease."""
    
    def get_supported_event_types(self) -> List[str]:
        """Return supported event types."""
        return ["RoundClose", "SecurityIssue", "PoolIncrease"]
    
    def extract(self) -> Dict[str, Any]:
        """Extract equity data from events."""
        rounds_data = []
        shareholders_data = []
        issuances_data = []
        
        # Track shareholders by name (unique identifier)
        shareholders_by_name = {}
        current_round = None
        first_round_name = None
        initial_round_created = False
        
        # Sort events by sequence to process in chronological order
        sorted_events = sorted(self._parsed_events, key=lambda x: (x.get("event_clock_seq", 0), x.get("event_id", "")))
        
        for event in sorted_events:
            event_type = event["event_type"]
            payload = event["payload"]
            
            if event_type == "RoundClose":
                round_name = payload.get("round_name", "Unknown Round")
                if first_round_name is None:
                    first_round_name = round_name
                current_round = round_name
                
                round_data = {
                    "round_name": round_name,
                    "round_date": payload.get("round_date", ""),
                    "pre_money_valuation": self.safe_decimal(payload.get("pre_money_valuation", 0)),
                    "new_money": self.safe_decimal(payload.get("new_money", 0)),
                    "post_money_valuation": self.safe_decimal(payload.get("post_money_valuation", 0)),
                    "price_per_share": self.safe_decimal(payload.get("price_per_share", 0)),
                    "currency": payload.get("currency", "USD"),
                    "params": payload.get("params", [])
                }
                rounds_data.append(round_data)
            
            elif event_type == "SecurityIssue":
                holder_name = self.get_holder_name(payload)
                group = payload.get("group", "Other")
                security_class = payload.get("security_class", "COMMON")
                
                # Handle different types of issuances
                if security_class in ["COMMON", "PREFERRED", "OPTION_ISO", "OPTION_NSO", "RSA", "RSU", "SAR"]:
                    # For equity instruments, use shares_issued if provided, otherwise calculate from investment
                    shares = self.safe_int(payload.get("shares_issued", 0))
                    investment_amount = self.safe_decimal(payload.get("investment_amount", 0))
                    
                    # If no shares provided but investment amount is, we'll let Excel calculate
                    if shares == 0 and investment_amount > 0:
                        shares = 0  # Will be calculated by Excel formula
                    
                    # Use holder_name as unique identifier
                    if holder_name not in shareholders_by_name:
                        shareholders_by_name[holder_name] = {
                            "holder_name": holder_name,
                            "group": group,
                            "security_class": security_class,
                            "total_shares": 0,
                            "price_per_share": self.safe_decimal(payload.get("price_per_share", 0))
                        }
                    
                    # Add shares to total
                    # If shares is 0 but we have investment amount, calculate shares for display
                    if shares == 0 and investment_amount > 0 and payload.get("price_per_share", 0) > 0:
                        price_per_share = self.safe_decimal(payload.get("price_per_share", 1))
                        calculated_shares = investment_amount / price_per_share
                        shareholders_by_name[holder_name]["total_shares"] += calculated_shares
                    else:
                        shareholders_by_name[holder_name]["total_shares"] += shares
                    
                    # Determine which round this issuance belongs to
                    if current_round is None:
                        issuance_round = "Initial"
                        # Create Initial round if not already created
                        if not initial_round_created:
                            initial_round_data = {
                                "round_name": "Initial",
                                "round_date": "",
                                "pre_money_valuation": 0,
                                "new_money": 0,
                                "post_money_valuation": 0,
                                "price_per_share": self.safe_decimal(payload.get("price_per_share", 0)),
                                "currency": "USD",
                                "params": []
                            }
                            rounds_data.append(initial_round_data)
                            initial_round_created = True
                    else:
                        issuance_round = current_round
                    
                    # Add to issuances for this round
                    issuances_data.append({
                        "round": issuance_round,
                        "holder_name": holder_name,
                        "group": group,
                        "new_shares": shares,
                        "issuance_type": security_class,
                        "investment_amount": investment_amount,
                        "price_per_share": self.safe_decimal(payload.get("price_per_share", 0))
                    })
            
            elif event_type == "PoolIncrease":
                # Add ESOP as a special shareholder
                holder_name = payload.get("holder_name", "Employee Stock Option Pool")
                group = payload.get("group", "Founders & ESOP")
                shares = self.safe_int(payload.get("shares_added", 0))
                
                if holder_name not in shareholders_by_name:
                    shareholders_by_name[holder_name] = {
                        "holder_name": holder_name,
                        "group": group,
                        "security_class": "ESOP",
                        "total_shares": 0,
                        "price_per_share": 0
                    }
                
                shareholders_by_name[holder_name]["total_shares"] += shares
                
                # Determine which round this issuance belongs to
                if current_round is None:
                    issuance_round = "Initial"
                else:
                    issuance_round = current_round
                
                issuances_data.append({
                    "round": issuance_round,
                    "holder_name": holder_name,
                    "group": group,
                    "new_shares": shares,
                    "issuance_type": "ESOP"
                })
        
        # Convert shareholders dict to list
        for holder_name, data in shareholders_by_name.items():
            shareholders_data.append({
                "holder_name": holder_name,
                "group": data["group"],
                "security_class": data["security_class"],
                "total_shares": data["total_shares"],
                "price_per_share": data["price_per_share"]
            })
        
        return {
            "rounds": rounds_data,
            "shareholders": shareholders_data,
            "issuances": issuances_data
        }
