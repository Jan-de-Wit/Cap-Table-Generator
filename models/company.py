"""
Company metadata models following Open Cap Table Format (OCF) principles.

This module defines the core company structure with comprehensive metadata
to ensure data portability and interoperability across different systems.
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from typing import Any, Optional
from datetime import datetime


@dataclass(frozen=True)
class CompanyAddress:
    """Company address information following OCF standards."""
    street_suite: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None


@dataclass(frozen=True)
class CompanyContact:
    """Company contact information."""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[CompanyAddress] = None


@dataclass(frozen=True)
class CompanyMetadata:
    """Comprehensive company metadata following OCF principles."""
    # Core identification
    company_id: str
    name: str
    legal_name: Optional[str] = None
    dba_name: Optional[str] = None
    
    # Legal structure
    jurisdiction: Optional[str] = None  # State/country of incorporation
    incorporation_date: Optional[str] = None  # ISO date format
    legal_structure: Optional[str] = None  # Corporation, LLC, etc.
    tax_id: Optional[str] = None  # EIN, SSN, etc.
    
    # Financial information
    base_currency: str = "USD"
    fiscal_year_end: Optional[str] = None  # MM-DD format
    
    # Contact information
    headquarters_address: Optional[CompanyAddress] = None
    registered_address: Optional[CompanyAddress] = None
    contact_info: Optional[CompanyContact] = None
    
    # Cap table specific
    authorized_shares: Optional[int] = None
    par_value_per_share: Optional[float] = None
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    created_by: Optional[str] = None
    last_updated: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    version: int = 1
    
    # Additional OCF-compliant fields
    custom_fields: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class PolicyFlag:
    """Policy flag following OCF standards for configuration management."""
    key: str
    value: Any
    source: str  # "policy", "bound_to_charter", "override", "user_preference"
    description: Optional[str] = None
    effective_date: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    created_by: Optional[str] = None


@dataclass(frozen=True)
class CompanyConfiguration:
    """Company configuration with policy flags and settings."""
    company_id: str
    policy_flags: list[PolicyFlag] = field(default_factory=list)
    custom_settings: dict[str, Any] = field(default_factory=dict)
    version: int = 1
    last_updated: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

