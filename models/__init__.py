"""
Cap Table Generator Models - OCF Enhanced

This package contains all data models following Open Cap Table Format (OCF) principles
for comprehensive cap table management with industry-standard interoperability.
"""

# Core enums
from .enums import SecurityType, EventType

# Company models
from .company import (
    CompanyAddress,
    CompanyContact,
    CompanyMetadata,
    PolicyFlag,
    CompanyConfiguration
)

# Stakeholder models
from .stakeholders import (
    StakeholderType,
    StakeholderGroup,
    StakeholderAddress,
    StakeholderContact,
    StakeholderMetadata,
    StakeholderRelationship,
    StakeholderRegistry
)

# Security models
from .securities import (
    LiquidationPreference,
    AntiDilutionProtection,
    ConversionRights,
    VotingRights,
    ProRataRights,
    VestingSchedule,
    SecurityTerms,
    SecurityClassMetadata,
    SecurityRegistry
)

# Event models
from .events import (
    TransactionType,
    EventStatus,
    EventMetadata,
    EventPayload,
    Event,
    EventEnvelope,
    EventRegistry
)

# Validation models
from .validation import (
    ValidationSeverity,
    ValidationRule,
    ValidationError,
    ValidationResult,
    ValidationSummary,
    OCFValidator
)

__all__ = [
    # Enums
    "SecurityType",
    "EventType",
    
    # Company
    "CompanyAddress",
    "CompanyContact", 
    "CompanyMetadata",
    "PolicyFlag",
    "CompanyConfiguration",
    
    # Stakeholders
    "StakeholderType",
    "StakeholderGroup",
    "StakeholderAddress",
    "StakeholderContact",
    "StakeholderMetadata",
    "StakeholderRelationship",
    "StakeholderRegistry",
    
    # Securities
    "LiquidationPreference",
    "AntiDilutionProtection",
    "ConversionRights",
    "VotingRights",
    "ProRataRights",
    "VestingSchedule",
    "SecurityTerms",
    "SecurityClassMetadata",
    "SecurityRegistry",
    
    # Events
    "TransactionType",
    "EventStatus",
    "EventMetadata",
    "EventPayload",
    "Event",
    "EventEnvelope",
    "EventRegistry",
    
    # Validation
    "ValidationSeverity",
    "ValidationRule",
    "ValidationError",
    "ValidationResult",
    "ValidationSummary",
    "OCFValidator",
]

