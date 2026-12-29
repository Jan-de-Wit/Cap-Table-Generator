"""
OCF-compliant validation framework for cap table data integrity.

This module provides comprehensive validation rules following Open Cap Table Format
principles to ensure data consistency, completeness, and interoperability.
"""

from __future__ import annotations

from dataclasses import dataclass
from dataclasses import field
from typing import Any, Dict, List, Optional, Set, Tuple
from datetime import datetime
from enum import Enum

from models.company import CompanyMetadata, CompanyConfiguration
from models.stakeholders import StakeholderMetadata, StakeholderRegistry
from models.securities import SecurityClassMetadata, SecurityRegistry
from models.events import EventEnvelope, EventRegistry, EventStatus


class ValidationSeverity(str, Enum):
    """Validation error severity levels."""
    ERROR = "ERROR"  # Must be fixed
    WARNING = "WARNING"  # Should be reviewed
    INFO = "INFO"  # Informational


class ValidationRule(str, Enum):
    """OCF-compliant validation rules."""
    # Company validation
    COMPANY_ID_UNIQUE = "COMPANY_ID_UNIQUE"
    COMPANY_NAME_REQUIRED = "COMPANY_NAME_REQUIRED"
    COMPANY_JURISDICTION_VALID = "COMPANY_JURISDICTION_VALID"
    COMPANY_CURRENCY_VALID = "COMPANY_CURRENCY_VALID"
    
    # Stakeholder validation
    STAKEHOLDER_ID_UNIQUE = "STAKEHOLDER_ID_UNIQUE"
    STAKEHOLDER_NAME_REQUIRED = "STAKEHOLDER_NAME_REQUIRED"
    STAKEHOLDER_TYPE_VALID = "STAKEHOLDER_TYPE_VALID"
    STAKEHOLDER_CONTACT_VALID = "STAKEHOLDER_CONTACT_VALID"
    
    # Security validation
    SECURITY_CLASS_ID_UNIQUE = "SECURITY_CLASS_ID_UNIQUE"
    SECURITY_TYPE_VALID = "SECURITY_TYPE_VALID"
    SECURITY_TERMS_CONSISTENT = "SECURITY_TERMS_CONSISTENT"
    SECURITY_SERIES_VALID = "SECURITY_SERIES_VALID"
    
    # Event validation
    EVENT_ID_UNIQUE = "EVENT_ID_UNIQUE"
    EVENT_CLOCK_SEQUENTIAL = "EVENT_CLOCK_SEQUENTIAL"
    EVENT_PAYLOAD_VALID = "EVENT_PAYLOAD_VALID"
    EVENT_METADATA_COMPLETE = "EVENT_METADATA_COMPLETE"
    
    # Cross-reference validation
    STAKEHOLDER_EXISTS = "STAKEHOLDER_EXISTS"
    SECURITY_CLASS_EXISTS = "SECURITY_CLASS_EXISTS"
    EVENT_DEPENDENCIES_VALID = "EVENT_DEPENDENCIES_VALID"
    
    # Business logic validation
    SHARE_COUNTS_CONSISTENT = "SHARE_COUNTS_CONSISTENT"
    VALUATION_CONSISTENT = "VALUATION_CONSISTENT"
    VESTING_SCHEDULE_VALID = "VESTING_SCHEDULE_VALID"
    LIQUIDATION_PREFERENCE_VALID = "LIQUIDATION_PREFERENCE_VALID"


@dataclass(frozen=True)
class ValidationError:
    """Individual validation error."""
    rule: ValidationRule
    severity: ValidationSeverity
    message: str
    field_path: Optional[str] = None
    entity_id: Optional[str] = None
    suggested_fix: Optional[str] = None
    context: Dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class ValidationResult:
    """Validation result for an entity or dataset."""
    entity_type: str
    entity_id: Optional[str]
    is_valid: bool
    errors: List[ValidationError] = field(default_factory=list)
    warnings: List[ValidationError] = field(default_factory=list)
    info: List[ValidationError] = field(default_factory=list)
    
    @property
    def all_issues(self) -> List[ValidationError]:
        """Get all validation issues (errors, warnings, info)."""
        return self.errors + self.warnings + self.info
    
    @property
    def has_errors(self) -> bool:
        """Check if there are any errors."""
        return len(self.errors) > 0


@dataclass(frozen=True)
class ValidationSummary:
    """Summary of validation results across all entities."""
    total_entities: int
    valid_entities: int
    entities_with_errors: int
    entities_with_warnings: int
    total_errors: int
    total_warnings: int
    total_info: int
    validation_timestamp: str = field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    validation_version: str = "1.0"


class OCFValidator:
    """OCF-compliant validator for cap table data."""
    
    def __init__(self):
        self.validation_rules: Set[ValidationRule] = set(ValidationRule)
        self.custom_rules: Dict[str, callable] = {}
    
    def validate_company(self, company: CompanyMetadata) -> ValidationResult:
        """Validate company metadata."""
        errors = []
        warnings = []
        info = []
        
        # Required fields
        if not company.name or not company.name.strip():
            errors.append(ValidationError(
                rule=ValidationRule.COMPANY_NAME_REQUIRED,
                severity=ValidationSeverity.ERROR,
                message="Company name is required",
                field_path="name"
            ))
        
        # Jurisdiction validation
        if company.jurisdiction and not self._is_valid_jurisdiction(company.jurisdiction):
            warnings.append(ValidationError(
                rule=ValidationRule.COMPANY_JURISDICTION_VALID,
                severity=ValidationSeverity.WARNING,
                message=f"Jurisdiction '{company.jurisdiction}' may not be valid",
                field_path="jurisdiction"
            ))
        
        # Currency validation
        if not self._is_valid_currency(company.base_currency):
            errors.append(ValidationError(
                rule=ValidationRule.COMPANY_CURRENCY_VALID,
                severity=ValidationSeverity.ERROR,
                message=f"Currency '{company.base_currency}' is not valid",
                field_path="base_currency"
            ))
        
        # Date validation
        if company.incorporation_date and not self._is_valid_date(company.incorporation_date):
            errors.append(ValidationError(
                rule=ValidationRule.COMPANY_JURISDICTION_VALID,  # Reusing rule for date validation
                severity=ValidationSeverity.ERROR,
                message="Incorporation date must be in YYYY-MM-DD format",
                field_path="incorporation_date"
            ))
        
        return ValidationResult(
            entity_type="company",
            entity_id=company.company_id,
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            info=info
        )
    
    def validate_stakeholder(self, stakeholder: StakeholderMetadata) -> ValidationResult:
        """Validate stakeholder metadata."""
        errors = []
        warnings = []
        info = []
        
        # Required fields
        if not stakeholder.name or not stakeholder.name.strip():
            errors.append(ValidationError(
                rule=ValidationRule.STAKEHOLDER_NAME_REQUIRED,
                severity=ValidationSeverity.ERROR,
                message="Stakeholder name is required",
                field_path="name"
            ))
        
        # Contact validation
        if stakeholder.contact_info:
            contact_errors = self._validate_contact_info(stakeholder.contact_info)
            errors.extend(contact_errors)
        
        # Tax ID validation
        if stakeholder.tax_id and not self._is_valid_tax_id(stakeholder.tax_id, stakeholder.jurisdiction):
            warnings.append(ValidationError(
                rule=ValidationRule.STAKEHOLDER_CONTACT_VALID,
                severity=ValidationSeverity.WARNING,
                message="Tax ID format may not be valid for the specified jurisdiction",
                field_path="tax_id"
            ))
        
        return ValidationResult(
            entity_type="stakeholder",
            entity_id=stakeholder.stakeholder_id,
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            info=info
        )
    
    def validate_security_class(self, security_class: SecurityClassMetadata) -> ValidationResult:
        """Validate security class metadata."""
        errors = []
        warnings = []
        info = []
        
        # Required fields
        if not security_class.name or not security_class.name.strip():
            errors.append(ValidationError(
                rule=ValidationRule.SECURITY_CLASS_ID_UNIQUE,
                severity=ValidationSeverity.ERROR,
                message="Security class name is required",
                field_path="name"
            ))
        
        # Terms validation
        terms_errors = self._validate_security_terms(security_class.terms)
        errors.extend(terms_errors)
        
        # Series validation
        if security_class.series_name and not self._is_valid_series_name(security_class.series_name):
            warnings.append(ValidationError(
                rule=ValidationRule.SECURITY_SERIES_VALID,
                severity=ValidationSeverity.WARNING,
                message=f"Series name '{security_class.series_name}' may not follow standard conventions",
                field_path="series_name"
            ))
        
        return ValidationResult(
            entity_type="security_class",
            entity_id=security_class.security_class_id,
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            info=info
        )
    
    def validate_event(self, event_envelope: EventEnvelope) -> ValidationResult:
        """Validate event envelope."""
        errors = []
        warnings = []
        info = []
        
        event = event_envelope.event
        
        # Required fields
        if not event.event_id or not event.event_id.strip():
            errors.append(ValidationError(
                rule=ValidationRule.EVENT_ID_UNIQUE,
                severity=ValidationSeverity.ERROR,
                message="Event ID is required",
                field_path="event_id"
            ))
        
        # Metadata validation
        meta_errors = self._validate_event_metadata(event.meta)
        errors.extend(meta_errors)
        
        # Payload validation
        payload_errors = self._validate_event_payload(event.payload)
        errors.extend(payload_errors)
        
        # Hash validation
        if not self._validate_event_hash(event_envelope):
            errors.append(ValidationError(
                rule=ValidationRule.EVENT_PAYLOAD_VALID,
                severity=ValidationSeverity.ERROR,
                message="Event hash validation failed",
                field_path="hash"
            ))
        
        return ValidationResult(
            entity_type="event",
            entity_id=event.event_id,
            is_valid=len(errors) == 0,
            errors=errors,
            warnings=warnings,
            info=info
        )
    
    def validate_cross_references(self, 
                                stakeholders: List[StakeholderMetadata],
                                securities: List[SecurityClassMetadata],
                                events: List[EventEnvelope]) -> List[ValidationError]:
        """Validate cross-references between entities."""
        errors = []
        
        # Create lookup sets
        stakeholder_ids = {s.stakeholder_id for s in stakeholders}
        security_class_ids = {s.security_class_id for s in securities}
        event_ids = {e.event.event_id for e in events}
        
        # Validate event references
        for event_envelope in events:
            event = event_envelope.event
            
            # Check affected stakeholders
            for stakeholder_id in event.payload.affected_stakeholders:
                if stakeholder_id not in stakeholder_ids:
                    errors.append(ValidationError(
                        rule=ValidationRule.STAKEHOLDER_EXISTS,
                        severity=ValidationSeverity.ERROR,
                        message=f"Event references non-existent stakeholder: {stakeholder_id}",
                        entity_id=event.event_id,
                        field_path="payload.affected_stakeholders"
                    ))
            
            # Check affected securities
            for security_class_id in event.payload.affected_securities:
                if security_class_id not in security_class_ids:
                    errors.append(ValidationError(
                        rule=ValidationRule.SECURITY_CLASS_EXISTS,
                        severity=ValidationSeverity.ERROR,
                        message=f"Event references non-existent security class: {security_class_id}",
                        entity_id=event.event_id,
                        field_path="payload.affected_securities"
                    ))
            
            # Check event dependencies
            for dependency_id in event.dependencies:
                if dependency_id not in event_ids:
                    errors.append(ValidationError(
                        rule=ValidationRule.EVENT_DEPENDENCIES_VALID,
                        severity=ValidationSeverity.ERROR,
                        message=f"Event references non-existent dependency: {dependency_id}",
                        entity_id=event.event_id,
                        field_path="dependencies"
                    ))
        
        return errors
    
    def validate_complete_dataset(self, 
                                company: CompanyMetadata,
                                stakeholders: List[StakeholderMetadata],
                                securities: List[SecurityClassMetadata],
                                events: List[EventEnvelope]) -> ValidationSummary:
        """Validate complete cap table dataset."""
        all_results = []
        
        # Validate individual entities
        company_result = self.validate_company(company)
        all_results.append(company_result)
        
        for stakeholder in stakeholders:
            stakeholder_result = self.validate_stakeholder(stakeholder)
            all_results.append(stakeholder_result)
        
        for security in securities:
            security_result = self.validate_security_class(security)
            all_results.append(security_result)
        
        for event in events:
            event_result = self.validate_event(event)
            all_results.append(event_result)
        
        # Validate cross-references
        cross_ref_errors = self.validate_cross_references(stakeholders, securities, events)
        if cross_ref_errors:
            cross_ref_result = ValidationResult(
                entity_type="cross_references",
                entity_id=None,
                is_valid=False,
                errors=cross_ref_errors
            )
            all_results.append(cross_ref_result)
        
        # Calculate summary
        total_entities = len(all_results)
        valid_entities = sum(1 for r in all_results if r.is_valid)
        entities_with_errors = sum(1 for r in all_results if r.has_errors)
        entities_with_warnings = sum(1 for r in all_results if len(r.warnings) > 0)
        
        total_errors = sum(len(r.errors) for r in all_results)
        total_warnings = sum(len(r.warnings) for r in all_results)
        total_info = sum(len(r.info) for r in all_results)
        
        return ValidationSummary(
            total_entities=total_entities,
            valid_entities=valid_entities,
            entities_with_errors=entities_with_errors,
            entities_with_warnings=entities_with_warnings,
            total_errors=total_errors,
            total_warnings=total_warnings,
            total_info=total_info
        )
    
    # Helper methods
    def _is_valid_jurisdiction(self, jurisdiction: str) -> bool:
        """Validate jurisdiction format."""
        # Basic validation - could be enhanced with actual jurisdiction database
        return len(jurisdiction) >= 2 and jurisdiction.isalpha()
    
    def _is_valid_currency(self, currency: str) -> bool:
        """Validate currency code."""
        valid_currencies = {"USD", "EUR", "GBP", "JPY", "CAD", "AUD", "CHF", "CNY"}
        return currency.upper() in valid_currencies
    
    def _is_valid_date(self, date_str: str) -> bool:
        """Validate ISO date format."""
        try:
            datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            return True
        except ValueError:
            return False
    
    def _validate_contact_info(self, contact_info) -> List[ValidationError]:
        """Validate contact information."""
        errors = []
        
        if contact_info.email and not self._is_valid_email(contact_info.email):
            errors.append(ValidationError(
                rule=ValidationRule.STAKEHOLDER_CONTACT_VALID,
                severity=ValidationSeverity.ERROR,
                message="Invalid email format",
                field_path="contact_info.email"
            ))
        
        return errors
    
    def _is_valid_email(self, email: str) -> bool:
        """Basic email validation."""
        import re
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def _is_valid_tax_id(self, tax_id: str, jurisdiction: Optional[str]) -> bool:
        """Validate tax ID format based on jurisdiction."""
        # Basic validation - could be enhanced with jurisdiction-specific rules
        return len(tax_id) >= 5 and tax_id.replace('-', '').replace(' ', '').isalnum()
    
    def _validate_security_terms(self, terms) -> List[ValidationError]:
        """Validate security terms."""
        errors = []
        
        # Validate liquidation preference
        if terms.liquidation_preference:
            lp = terms.liquidation_preference
            if lp.multiple < 0:
                errors.append(ValidationError(
                    rule=ValidationRule.LIQUIDATION_PREFERENCE_VALID,
                    severity=ValidationSeverity.ERROR,
                    message="Liquidation preference multiple must be non-negative",
                    field_path="terms.liquidation_preference.multiple"
                ))
        
        # Validate vesting schedule
        if terms.vesting_schedule:
            vs = terms.vesting_schedule
            if vs.cliff_months < 0 or vs.vesting_months < 0:
                errors.append(ValidationError(
                    rule=ValidationRule.VESTING_SCHEDULE_VALID,
                    severity=ValidationSeverity.ERROR,
                    message="Vesting periods must be non-negative",
                    field_path="terms.vesting_schedule"
                ))
        
        return errors
    
    def _is_valid_series_name(self, series_name: str) -> bool:
        """Validate series name format."""
        # Basic validation for common series naming patterns
        valid_patterns = [
            r'^Series [A-Z]$',  # Series A, Series B, etc.
            r'^Seed$',
            r'^Pre-Seed$',
            r'^Bridge$'
        ]
        import re
        return any(re.match(pattern, series_name) for pattern in valid_patterns)
    
    def _validate_event_metadata(self, metadata) -> List[ValidationError]:
        """Validate event metadata."""
        errors = []
        
        # Validate timestamps
        if not self._is_valid_date(metadata.created_at):
            errors.append(ValidationError(
                rule=ValidationRule.EVENT_METADATA_COMPLETE,
                severity=ValidationSeverity.ERROR,
                message="Invalid created_at timestamp",
                field_path="meta.created_at"
            ))
        
        if metadata.effective_date and not self._is_valid_date(metadata.effective_date):
            errors.append(ValidationError(
                rule=ValidationRule.EVENT_METADATA_COMPLETE,
                severity=ValidationSeverity.ERROR,
                message="Invalid effective_date timestamp",
                field_path="meta.effective_date"
            ))
        
        return errors
    
    def _validate_event_payload(self, payload) -> List[ValidationError]:
        """Validate event payload."""
        errors = []
        
        # Validate monetary amounts
        for currency, amount in payload.monetary_amounts.items():
            if not self._is_valid_currency(currency):
                errors.append(ValidationError(
                    rule=ValidationRule.EVENT_PAYLOAD_VALID,
                    severity=ValidationSeverity.ERROR,
                    message=f"Invalid currency: {currency}",
                    field_path="payload.monetary_amounts"
                ))
            
            if amount < 0:
                errors.append(ValidationError(
                    rule=ValidationRule.EVENT_PAYLOAD_VALID,
                    severity=ValidationSeverity.ERROR,
                    message=f"Monetary amount cannot be negative: {amount}",
                    field_path="payload.monetary_amounts"
                ))
        
        # Validate share amounts
        for security_class, shares in payload.share_amounts.items():
            if shares < 0:
                errors.append(ValidationError(
                    rule=ValidationRule.EVENT_PAYLOAD_VALID,
                    severity=ValidationSeverity.ERROR,
                    message=f"Share amount cannot be negative: {shares}",
                    field_path="payload.share_amounts"
                ))
        
        return errors
    
    def _validate_event_hash(self, event_envelope: EventEnvelope) -> bool:
        """Validate event hash integrity."""
        # This would implement actual hash validation
        # For now, just check that hash is present and non-empty
        return bool(event_envelope.hash and event_envelope.hash.strip())

