"""
Stakeholder and holder models following Open Cap Table Format (OCF) principles.

This module defines comprehensive stakeholder structures with proper
classification, contact information, and relationship tracking.
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from typing import Any, Optional, List
from datetime import datetime
from enum import Enum


class StakeholderType(str, Enum):
    """OCF-compliant stakeholder types."""
    # Founders and Management
    FOUNDER = "FOUNDER"
    CO_FOUNDER = "CO_FOUNDER"
    CEO = "CEO"
    EXECUTIVE = "EXECUTIVE"
    
    # Employees
    EMPLOYEE = "EMPLOYEE"
    CONTRACTOR = "CONTRACTOR"
    ADVISOR = "ADVISOR"
    CONSULTANT = "CONSULTANT"
    
    # Investors
    ANGEL_INVESTOR = "ANGEL_INVESTOR"
    VENTURE_CAPITAL = "VENTURE_CAPITAL"
    PRIVATE_EQUITY = "PRIVATE_EQUITY"
    STRATEGIC_INVESTOR = "STRATEGIC_INVESTOR"
    CORPORATE_VENTURE = "CORPORATE_VENTURE"
    
    # Investment Vehicles
    SPV = "SPV"  # Special Purpose Vehicle
    SYNDICATE = "SYNDICATE"
    CROWDFUNDING = "CROWDFUNDING"
    FUND = "FUND"
    
    # Other Entities
    TRUST = "TRUST"
    ESTATE = "ESTATE"
    PARTNERSHIP = "PARTNERSHIP"
    CORPORATION = "CORPORATION"
    LLC = "LLC"
    
    # Special Categories
    EMPLOYEE_POOL = "EMPLOYEE_POOL"
    TREASURY = "TREASURY"
    UNKNOWN = "UNKNOWN"


class StakeholderGroup(str, Enum):
    """High-level stakeholder groupings for cap table organization."""
    FOUNDERS_ESOP = "Founders & ESOP"
    DIRECT_SHAREHOLDERS = "Direct shareholders"
    INVESTORS = "Investors"
    EMPLOYEES = "Employees"
    ADVISORS = "Advisors"
    OTHER = "Other"


@dataclass(frozen=True)
class StakeholderAddress:
    """Stakeholder address information."""
    street_suite: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    postal_code: Optional[str] = None
    country: Optional[str] = None


@dataclass(frozen=True)
class StakeholderContact:
    """Stakeholder contact information."""
    email: Optional[str] = None
    phone: Optional[str] = None
    address: Optional[StakeholderAddress] = None
    preferred_contact_method: Optional[str] = None


@dataclass(frozen=True)
class StakeholderMetadata:
    """Comprehensive stakeholder metadata following OCF principles."""
    # Core identification
    stakeholder_id: str
    name: str
    stakeholder_type: StakeholderType
    stakeholder_group: StakeholderGroup
    legal_name: Optional[str] = None
    dba_name: Optional[str] = None
    
    # Legal information
    jurisdiction: Optional[str] = None  # State/country of residence/incorporation
    tax_id: Optional[str] = None  # SSN, EIN, etc.
    legal_structure: Optional[str] = None  # Individual, Corporation, LLC, etc.
    
    # Contact information
    contact_info: Optional[StakeholderContact] = None
    
    # Relationship information
    parent_entity: Optional[str] = None  # For SPVs, subsidiaries, etc.
    relationship_type: Optional[str] = None  # "subsidiary", "affiliate", etc.
    
    # Cap table specific
    is_issuer: bool = False  # True if this is the company itself
    is_affiliate: bool = False  # True if affiliated with company
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    created_by: Optional[str] = None
    last_updated: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    version: int = 1
    
    # Additional OCF-compliant fields
    custom_fields: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class StakeholderRelationship:
    """Relationship between stakeholders (e.g., parent-child, affiliate)."""
    from_stakeholder_id: str
    to_stakeholder_id: str
    relationship_type: str  # "parent", "subsidiary", "affiliate", "trustee", etc.
    effective_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")


@dataclass(frozen=True)
class StakeholderRegistry:
    """Registry of all stakeholders for a company."""
    company_id: str
    stakeholders: List[StakeholderMetadata] = field(default_factory=list)
    relationships: List[StakeholderRelationship] = field(default_factory=list)
    version: int = 1
    last_updated: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")

