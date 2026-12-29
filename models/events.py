"""
Enhanced event models following Open Cap Table Format (OCF) principles.

This module defines comprehensive event structures with proper
transaction types, metadata, and audit trails following industry standards.
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from typing import Any, Optional, List, Dict
from datetime import datetime
from enum import Enum

from models.enums import EventType


class TransactionType(str, Enum):
    """OCF-compliant transaction types for comprehensive event classification."""
    # Issuance Events
    SECURITY_ISSUANCE = "SECURITY_ISSUANCE"
    OPTION_GRANT = "OPTION_GRANT"
    WARRANT_ISSUANCE = "WARRANT_ISSUANCE"
    POOL_CREATION = "POOL_CREATION"
    POOL_INCREASE = "POOL_INCREASE"
    
    # Exercise and Conversion Events
    OPTION_EXERCISE = "OPTION_EXERCISE"
    WARRANT_EXERCISE = "WARRANT_EXERCISE"
    CONVERSION = "CONVERSION"
    AUTOMATIC_CONVERSION = "AUTOMATIC_CONVERSION"
    
    # Transfer Events
    TRANSFER = "TRANSFER"
    SECONDARY_SALE = "SECONDARY_SALE"
    GIFT = "GIFT"
    INHERITANCE = "INHERITANCE"
    DIVORCE_SETTLEMENT = "DIVORCE_SETTLEMENT"
    
    # Corporate Actions
    STOCK_SPLIT = "STOCK_SPLIT"
    REVERSE_SPLIT = "REVERSE_SPLIT"
    DIVIDEND = "DIVIDEND"
    STOCK_DIVIDEND = "STOCK_DIVIDEND"
    RECAPITALIZATION = "RECAPITALIZATION"
    
    # Repurchase and Redemption
    REPURCHASE = "REPURCHASE"
    REDEMPTION = "REDEMPTION"
    FORFEITURE = "FORFEITURE"
    CANCELLATION = "CANCELLATION"
    
    # Financing Events
    ROUND_CLOSE = "ROUND_CLOSE"
    BRIDGE_FINANCING = "BRIDGE_FINANCING"
    DEBT_FINANCING = "DEBT_FINANCING"
    
    # Liquidity Events
    IPO = "IPO"
    ACQUISITION = "ACQUISITION"
    MERGER = "MERGER"
    LIQUIDATION = "LIQUIDATION"
    TENDER_OFFER = "TENDER_OFFER"
    
    # Other Events
    NAME_CHANGE = "NAME_CHANGE"
    JURISDICTION_CHANGE = "JURISDICTION_CHANGE"
    REORGANIZATION = "REORGANIZATION"
    CUSTOM = "CUSTOM"


class EventStatus(str, Enum):
    """Event processing status."""
    PENDING = "PENDING"
    PROCESSED = "PROCESSED"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"


@dataclass(frozen=True)
class EventMetadata:
    """Enhanced event metadata following OCF standards."""
    # Core identification
    source_doc_hash: str
    created_by: str
    created_at: str  # ISO timestamp (UTC)
    event_clock_iso: str
    event_clock_seq: int
    
    # Additional OCF-compliant metadata
    transaction_type: Optional[TransactionType] = None
    effective_date: Optional[str] = None  # When the event actually occurred
    approval_date: Optional[str] = None  # When the event was approved
    filing_date: Optional[str] = None  # When filed with authorities
    
    # Audit trail
    approved_by: Optional[str] = None
    reviewed_by: Optional[str] = None
    legal_review: Optional[bool] = None
    
    # Processing information
    status: EventStatus = EventStatus.PENDING
    processing_notes: Optional[str] = None
    validation_errors: List[str] = field(default_factory=list)
    
    # Additional context
    related_events: List[str] = field(default_factory=list)  # Event IDs
    external_references: Dict[str, str] = field(default_factory=dict)
    custom_metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EventPayload:
    """Enhanced event payload with OCF-compliant structure."""
    # Core transaction data
    transaction_data: Dict[str, Any]
    
    # Additional OCF-compliant fields
    affected_securities: List[str] = field(default_factory=list)  # Security class IDs
    affected_stakeholders: List[str] = field(default_factory=list)  # Stakeholder IDs
    monetary_amounts: Dict[str, float] = field(default_factory=dict)  # Currency -> Amount
    share_amounts: Dict[str, int] = field(default_factory=dict)  # Security class -> Shares
    
    # Legal and compliance
    legal_documents: List[str] = field(default_factory=list)  # Document references
    regulatory_filings: List[str] = field(default_factory=list)  # Filing references
    compliance_flags: List[str] = field(default_factory=list)
    
    # Additional context
    business_justification: Optional[str] = None
    market_conditions: Optional[Dict[str, Any]] = None
    custom_fields: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class Event:
    """Enhanced event structure following OCF principles."""
    # Core identification
    event_id: str
    event_type: EventType
    payload: EventPayload
    meta: EventMetadata
    version: int = 1
    
    # Additional OCF-compliant fields
    company_id: Optional[str] = None
    event_category: Optional[str] = None  # "issuance", "transfer", "corporate_action", etc.
    priority: int = 0  # Higher number = higher priority
    dependencies: List[str] = field(default_factory=list)  # Event IDs that must be processed first


@dataclass(frozen=True)
class EventEnvelope:
    """Enhanced event envelope with OCF-compliant integrity and metadata."""
    event: Event
    hash: str  # hash of event for integrity
    signature: Optional[str] = None  # Digital signature if available
    tags: Dict[str, str] = field(default_factory=dict)
    
    # Additional OCF-compliant fields
    envelope_version: str = "1.0"
    schema_version: str = "1.0"
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    envelope_metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class EventRegistry:
    """Registry of all events for a company following OCF principles."""
    company_id: str
    events: List[EventEnvelope] = field(default_factory=list)
    event_clock: int = 0  # Monotonic counter for event ordering
    version: int = 1
    last_updated: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    
    # Additional OCF-compliant fields
    processing_status: Dict[str, EventStatus] = field(default_factory=dict)  # Event ID -> Status
    validation_summary: Dict[str, Any] = field(default_factory=dict)
    audit_trail: List[Dict[str, Any]] = field(default_factory=list)

