"""
Security and instrument models following Open Cap Table Format (OCF) principles.

This module defines comprehensive security structures with proper
classification, rights, and terms following industry standards.
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from typing import Any, Optional, List, Dict
from datetime import datetime
from enum import Enum


class SecurityType(str, Enum):
    """OCF-compliant security types with comprehensive coverage."""
    # Common Stock Variants
    COMMON = "COMMON"
    COMMON_CLASS_B = "COMMON_CLASS_B"
    COMMON_NON_VOTING = "COMMON_NON_VOTING"
    COMMON_TRACKING = "COMMON_TRACKING"
    
    # Preferred Stock Variants
    PREFERRED = "PREFERRED"
    PARTICIPATING_PREFERRED = "PARTICIPATING_PREFERRED"
    CAPPED_PARTICIPATING_PREFERRED = "CAPPED_PARTICIPATING_PREFERRED"
    NON_PARTICIPATING_PREFERRED = "NON_PARTICIPATING_PREFERRED"
    REDEEMABLE_PREFERRED = "REDEEMABLE_PREFERRED"
    CONVERTIBLE_PREFERRED = "CONVERTIBLE_PREFERRED"
    
    # Convertible Instruments
    SAFE_PRE_MONEY = "SAFE_PRE_MONEY"
    SAFE_POST_MONEY = "SAFE_POST_MONEY"
    CONVERTIBLE_NOTE = "CONVERTIBLE_NOTE"
    CONVERTIBLE_EQUITY = "CONVERTIBLE_EQUITY"
    SAFT = "SAFT"  # Simple Agreement for Future Tokens
    
    # Options and Awards
    INCENTIVE_STOCK_OPTION = "INCENTIVE_STOCK_OPTION"
    NON_QUALIFIED_STOCK_OPTION = "NON_QUALIFIED_STOCK_OPTION"
    RESTRICTED_STOCK_AWARD = "RESTRICTED_STOCK_AWARD"
    RESTRICTED_STOCK_UNIT = "RESTRICTED_STOCK_UNIT"
    PERFORMANCE_STOCK_UNIT = "PERFORMANCE_STOCK_UNIT"
    STOCK_APPRECIATION_RIGHT = "STOCK_APPRECIATION_RIGHT"
    PHANTOM_STOCK = "PHANTOM_STOCK"
    
    # Warrants and Debt
    WARRANT = "WARRANT"
    TOKEN_WARRANT = "TOKEN_WARRANT"
    SENIOR_DEBT = "SENIOR_DEBT"
    SUBORDINATED_DEBT = "SUBORDINATED_DEBT"
    MEZZANINE_DEBT = "MEZZANINE_DEBT"
    
    # Specialized Instruments
    PROFITS_INTEREST_UNIT = "PROFITS_INTEREST_UNIT"  # LLC
    TRACKING_STOCK = "TRACKING_STOCK"
    REVENUE_SHARE = "REVENUE_SHARE"
    EMPLOYEE_STOCK_OPTION_POOL = "EMPLOYEE_STOCK_OPTION_POOL"
    
    # Token/Web3 Instruments
    UTILITY_TOKEN = "UTILITY_TOKEN"
    SECURITY_TOKEN = "SECURITY_TOKEN"
    GOVERNANCE_TOKEN = "GOVERNANCE_TOKEN"


class SecurityClass(str, Enum):
    """High-level security classes for grouping."""
    EQUITY = "EQUITY"
    DEBT = "DEBT"
    DERIVATIVE = "DERIVATIVE"
    TOKEN = "TOKEN"
    POOL = "POOL"


@dataclass(frozen=True)
class LiquidationPreference:
    """Liquidation preference terms following OCF standards."""
    multiple: float = 1.0
    participating: bool = False
    cap_multiple: Optional[float] = None  # For capped participating
    seniority: str = "pari_passu"  # "senior", "pari_passu", "junior"
    description: Optional[str] = None


@dataclass(frozen=True)
class AntiDilutionProtection:
    """Anti-dilution protection terms."""
    type: str  # "broad_based_weighted_average", "narrow_based_weighted_average", "full_ratchet"
    denominator_includes_pool: bool = True
    denominator_includes_treasury: bool = False
    adjustment_threshold: Optional[float] = None  # Minimum price reduction to trigger
    description: Optional[str] = None


@dataclass(frozen=True)
class ConversionRights:
    """Conversion rights and terms."""
    automatic_conversion_triggers: List[str] = field(default_factory=list)
    conversion_ratio: float = 1.0
    conversion_price: Optional[float] = None
    forced_conversion_threshold: Optional[float] = None
    conversion_formula: Optional[str] = None
    description: Optional[str] = None


@dataclass(frozen=True)
class VotingRights:
    """Voting rights and provisions."""
    votes_per_share: float = 1.0
    class_voting: bool = True
    protective_provisions: List[str] = field(default_factory=list)
    voting_agreement: Optional[str] = None
    description: Optional[str] = None


@dataclass(frozen=True)
class ProRataRights:
    """Pro rata participation rights."""
    enabled: bool = False
    percentage: Optional[float] = None  # Fixed percentage if applicable
    super_pro_rata: bool = False
    super_pro_rata_multiple: Optional[float] = None
    fixed_percentage_maintenance: bool = False
    fixed_percentage: Optional[float] = None
    description: Optional[str] = None


@dataclass(frozen=True)
class VestingSchedule:
    """Vesting schedule for equity awards."""
    type: str = "time_based"  # "time_based", "performance_based", "milestone_based"
    cliff_months: int = 0
    vesting_months: int = 48
    vested_shares: int = 0
    acceleration_triggers: List[str] = field(default_factory=list)
    vesting_formula: Optional[str] = None
    description: Optional[str] = None


@dataclass(frozen=True)
class SecurityTerms:
    """Comprehensive security terms following OCF standards."""
    # Basic terms
    par_value: Optional[float] = None
    issue_price: Optional[float] = None
    authorized_shares: Optional[int] = None
    issued_shares: Optional[int] = None
    outstanding_shares: Optional[int] = None
    
    # Rights and preferences
    liquidation_preference: Optional[LiquidationPreference] = None
    anti_dilution: Optional[AntiDilutionProtection] = None
    conversion_rights: Optional[ConversionRights] = None
    voting_rights: Optional[VotingRights] = None
    pro_rata_rights: Optional[ProRataRights] = None
    vesting_schedule: Optional[VestingSchedule] = None
    
    # Additional terms
    dividend_rate: Optional[float] = None
    dividend_type: Optional[str] = None  # "cumulative", "non_cumulative"
    redemption_rights: Optional[Dict[str, Any]] = None
    transfer_restrictions: Optional[List[str]] = None
    
    # Metadata
    description: Optional[str] = None
    custom_terms: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SecurityClassMetadata:
    """Security class metadata following OCF principles."""
    # Core identification
    security_class_id: str
    name: str
    security_type: SecurityType
    security_class: SecurityClass
    
    # Series information
    series_name: Optional[str] = None  # "Series A", "Series B", etc.
    series_letter: Optional[str] = None  # "A", "B", "C", etc.
    seniority: int = 0  # Higher number = more senior
    
    # Terms and rights
    terms: SecurityTerms = field(default_factory=SecurityTerms)
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    created_by: Optional[str] = None
    last_updated: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    version: int = 1
    
    # Additional OCF-compliant fields
    custom_fields: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class SecurityRegistry:
    """Registry of all security classes for a company."""
    company_id: str
    security_classes: List[SecurityClassMetadata] = field(default_factory=list)
    version: int = 1
    last_updated: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

