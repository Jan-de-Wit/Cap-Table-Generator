# OCF-Enhanced JSON Schema Technical Specification

This document provides the complete technical specification for the OCF-enhanced JSON input format used by the Cap Table Generator. The schema now incorporates Open Cap Table Format (OCF) principles for enhanced data portability, interoperability, and industry-standard compliance.

## Table of Contents

1. [OCF Integration Overview](#ocf-integration-overview)
2. [Schema Architecture](#schema-architecture)
3. [Company Metadata Structure](#company-metadata-structure)
4. [Stakeholder Management](#stakeholder-management)
5. [Security Classification](#security-classification)
6. [Event-Driven Transactions](#event-driven-transactions)
7. [Validation Framework](#validation-framework)
8. [Data Integrity & Audit Trail](#data-integrity--audit-trail)
9. [Interoperability Features](#interoperability-features)
10. [Migration Guide](#migration-guide)

## OCF Integration Overview

The enhanced schema incorporates key OCF principles:

### 1. Standardized Data Representation
- **JSON-based format** with comprehensive metadata
- **Industry-standard terminology** and structures
- **Consistent field naming** conventions
- **Extensible schema** for future enhancements

### 2. Comprehensive Data Structure
- **Company metadata** with legal and financial information
- **Stakeholder registry** with contact and relationship data
- **Security classification** with comprehensive rights and terms
- **Transaction history** with detailed audit trails

### 3. Event-Driven Record Keeping
- **Immutable event log** with chronological processing
- **Detailed transaction metadata** for audit compliance
- **Cross-reference validation** between entities
- **Deterministic processing** with event clock sequencing

### 4. Data Portability & Interoperability
- **OCF-compliant field structures** for easy data exchange
- **Standardized validation rules** for data integrity
- **Comprehensive error reporting** with suggested fixes
- **Version-controlled schema** for backward compatibility

## Schema Architecture

### Core Components

The enhanced schema consists of five main components:

```json
{
  "company": {
    "company_id": "uuid",
    "name": "Acme Corporation",
    "legal_name": "Acme Corporation, Inc.",
    "jurisdiction": "Delaware",
    "incorporation_date": "2020-01-15",
    "base_currency": "USD",
    "headquarters_address": { /* address object */ },
    "contact_info": { /* contact object */ },
    "authorized_shares": 100000000,
    "par_value_per_share": 0.001
  },
  "stakeholders": [
    {
      "stakeholder_id": "uuid",
      "name": "Alice Johnson",
      "stakeholder_type": "FOUNDER",
      "stakeholder_group": "Founders & ESOP",
      "contact_info": { /* contact object */ },
      "is_issuer": false
    }
  ],
  "security_classes": [
    {
      "security_class_id": "uuid",
      "name": "Common Stock",
      "security_type": "COMMON",
      "series_name": null,
      "terms": { /* comprehensive terms object */ }
    }
  ],
  "events": [
    {
      "event_id": "uuid",
      "event_type": "SecurityIssue",
      "transaction_type": "SECURITY_ISSUANCE",
      "payload": { /* enhanced payload structure */ },
      "meta": { /* comprehensive metadata */ },
      "company_id": "uuid"
    }
  ],
  "validation_summary": {
    "total_entities": 150,
    "valid_entities": 148,
    "total_errors": 2,
    "total_warnings": 5
  }
}
```

## Company Metadata Structure

### Enhanced Company Information

```json
{
  "company": {
    "company_id": "comp_001",
    "name": "Acme Corporation",
    "legal_name": "Acme Corporation, Inc.",
    "dba_name": "Acme",
    "jurisdiction": "Delaware",
    "incorporation_date": "2020-01-15",
    "legal_structure": "Corporation",
    "tax_id": "12-3456789",
    "base_currency": "USD",
    "fiscal_year_end": "12-31",
    "headquarters_address": {
      "street_suite": "123 Main Street, Suite 100",
      "city": "San Francisco",
      "state": "CA",
      "postal_code": "94105",
      "country": "USA"
    },
    "registered_address": {
      "street_suite": "1209 Orange Street",
      "city": "Wilmington",
      "state": "DE",
      "postal_code": "19801",
      "country": "USA"
    },
    "contact_info": {
      "name": "Legal Department",
      "email": "legal@acme.com",
      "phone": "+1-555-0123",
      "address": { /* address object */ }
    },
    "authorized_shares": 100000000,
    "par_value_per_share": 0.001,
    "created_at": "2023-01-01T00:00:00Z",
    "created_by": "system",
    "version": 1
  }
}
```

### Policy Configuration

```json
{
  "policy_flags": [
    {
      "key": "fd.includeUnallocatedPool",
      "value": true,
      "source": "policy",
      "description": "Include unallocated option pool in fully diluted calculations",
      "effective_date": "2023-01-01"
    },
    {
      "key": "rsu.countAt",
      "value": "settlement",
      "source": "policy",
      "description": "Count RSUs at settlement rather than grant"
    }
  ]
}
```

## Stakeholder Management

### Comprehensive Stakeholder Types

The enhanced schema supports OCF-compliant stakeholder classification:

```json
{
  "stakeholders": [
    {
      "stakeholder_id": "stakeholder_001",
      "name": "Alice Johnson",
      "legal_name": "Alice Johnson",
      "stakeholder_type": "FOUNDER",
      "stakeholder_group": "Founders & ESOP",
      "jurisdiction": "California",
      "tax_id": "123-45-6789",
      "legal_structure": "Individual",
      "contact_info": {
        "email": "alice@acme.com",
        "phone": "+1-555-0124",
        "address": {
          "street_suite": "456 Oak Avenue",
          "city": "Palo Alto",
          "state": "CA",
          "postal_code": "94301",
          "country": "USA"
        },
        "preferred_contact_method": "email"
      },
      "is_issuer": false,
      "is_affiliate": false,
      "created_at": "2023-01-01T00:00:00Z",
      "version": 1
    }
  ]
}
```

### Stakeholder Relationships

```json
{
  "relationships": [
    {
      "from_stakeholder_id": "stakeholder_001",
      "to_stakeholder_id": "trust_001",
      "relationship_type": "trustee",
      "effective_date": "2023-06-01",
      "description": "Alice Johnson as trustee of Alice Johnson Trust"
    }
  ]
}
```

## Security Classification

### Enhanced Security Types

The schema now includes comprehensive OCF-compliant security types:

```json
{
  "security_classes": [
    {
      "security_class_id": "security_001",
      "name": "Series A Preferred Stock",
      "security_type": "PREFERRED",
      "security_class": "EQUITY",
      "series_name": "Series A",
      "series_letter": "A",
      "seniority": 1,
      "terms": {
        "par_value": 0.001,
        "issue_price": 1.00,
        "authorized_shares": 10000000,
        "issued_shares": 5000000,
        "outstanding_shares": 5000000,
        "liquidation_preference": {
          "multiple": 1.0,
          "participating": false,
          "cap_multiple": null,
          "seniority": "pari_passu"
        },
        "anti_dilution": {
          "type": "broad_based_weighted_average",
          "denominator_includes_pool": true,
          "denominator_includes_treasury": false,
          "adjustment_threshold": 0.1
        },
        "conversion_rights": {
          "automatic_conversion_triggers": ["qualified_ipo", "majority_vote"],
          "conversion_ratio": 1.0,
          "forced_conversion_threshold": 0.5
        },
        "voting_rights": {
          "votes_per_share": 1.0,
          "class_voting": true,
          "protective_provisions": ["new_securities", "option_pool_increase"]
        },
        "pro_rata_rights": {
          "enabled": true,
          "super_pro_rata": false
        }
      },
      "created_at": "2023-01-01T00:00:00Z",
      "version": 1
    }
  ]
}
```

## Event-Driven Transactions

### Enhanced Event Structure

Events now include comprehensive OCF-compliant metadata:

```json
{
  "events": [
    {
      "event_id": "evt_001",
      "event_type": "SecurityIssue",
      "transaction_type": "SECURITY_ISSUANCE",
      "event_category": "issuance",
      "company_id": "comp_001",
      "priority": 0,
      "dependencies": [],
      "payload": {
        "transaction_data": {
          "holder_id": "stakeholder_001",
          "security_class": "COMMON",
          "shares_issued": 10000000,
          "price_per_share": 0.001,
          "investment_amount": 10000
        },
        "affected_securities": ["security_001"],
        "affected_stakeholders": ["stakeholder_001"],
        "monetary_amounts": {
          "USD": 10000
        },
        "share_amounts": {
          "COMMON": 10000000
        },
        "legal_documents": ["doc_founder_grant_2023"],
        "business_justification": "Initial founder equity grant"
      },
      "meta": {
        "source_doc_hash": "doc_founder_grant_2023",
        "created_by": "company_admin",
        "created_at": "2023-01-01T00:00:00Z",
        "event_clock_iso": "2023-01-01T00:00:00.000000Z",
        "event_clock_seq": 0,
        "transaction_type": "SECURITY_ISSUANCE",
        "effective_date": "2023-01-01",
        "approval_date": "2023-01-01",
        "approved_by": "board_resolution_001",
        "reviewed_by": "legal_counsel",
        "legal_review": true,
        "status": "PROCESSED",
        "related_events": [],
        "external_references": {
          "board_resolution": "BR-2023-001",
          "legal_opinion": "LO-2023-001"
        }
      },
      "version": 1
    }
  ]
}
```

### Event Envelope with Integrity

```json
{
  "event_envelope": {
    "event": { /* event object */ },
    "hash": "sha256_hash_of_event_content",
    "signature": "digital_signature_if_available",
    "tags": {
      "environment": "production",
      "compliance_level": "audit_ready"
    },
    "envelope_version": "1.0",
    "schema_version": "1.0",
    "created_at": "2023-01-01T00:00:00Z",
    "envelope_metadata": {
      "processing_engine": "cap_table_generator_v2.0",
      "validation_level": "strict"
    }
  }
}
```

## Validation Framework

### Comprehensive Validation Rules

The enhanced schema includes OCF-compliant validation:

```json
{
  "validation_summary": {
    "total_entities": 150,
    "valid_entities": 148,
    "entities_with_errors": 2,
    "entities_with_warnings": 5,
    "total_errors": 2,
    "total_warnings": 5,
    "total_info": 12,
    "validation_timestamp": "2023-01-01T12:00:00Z",
    "validation_version": "1.0"
  },
  "validation_results": [
    {
      "entity_type": "stakeholder",
      "entity_id": "stakeholder_001",
      "is_valid": true,
      "errors": [],
      "warnings": [
        {
          "rule": "STAKEHOLDER_CONTACT_VALID",
          "severity": "WARNING",
          "message": "Phone number format may not be valid",
          "field_path": "contact_info.phone",
          "suggested_fix": "Use international format: +1-555-012-3456"
        }
      ],
      "info": [
        {
          "rule": "STAKEHOLDER_TYPE_VALID",
          "severity": "INFO",
          "message": "Stakeholder type verified against OCF standards"
        }
      ]
    }
  ]
}
```

### Validation Rules

The framework includes comprehensive validation rules:

- **Company validation**: ID uniqueness, required fields, jurisdiction validity
- **Stakeholder validation**: Contact information, tax ID format, relationship integrity
- **Security validation**: Terms consistency, series naming, rights validation
- **Event validation**: Clock sequencing, payload integrity, cross-references
- **Cross-reference validation**: Entity existence, dependency validation
- **Business logic validation**: Share count consistency, valuation logic, vesting schedules

## Data Integrity & Audit Trail

### Immutable Event Log

All changes are recorded as immutable events:

```json
{
  "audit_trail": [
    {
      "timestamp": "2023-01-01T00:00:00Z",
      "action": "CREATE",
      "entity_type": "stakeholder",
      "entity_id": "stakeholder_001",
      "user": "system",
      "changes": {
        "name": null,
        "stakeholder_type": null,
        "contact_info": null
      }
    },
    {
      "timestamp": "2023-01-01T00:05:00Z",
      "action": "UPDATE",
      "entity_type": "stakeholder",
      "entity_id": "stakeholder_001",
      "user": "admin",
      "changes": {
        "contact_info.phone": "+1-555-012-3456"
      }
    }
  ]
}
```

### Event Clock Sequencing

Events are processed in strict chronological order:

```json
{
  "event_clock": 0,
  "events": [
    {
      "event_clock_seq": 0,
      "event_clock_iso": "2023-01-01T00:00:00.000000Z"
    },
    {
      "event_clock_seq": 1,
      "event_clock_iso": "2023-01-01T00:05:00.000000Z"
    }
  ]
}
```

## Interoperability Features

### OCF Compliance

The schema is designed for maximum interoperability:

- **Standardized field names** following OCF conventions
- **Comprehensive metadata** for data lineage
- **Extensible structure** for future enhancements
- **Validation framework** for data integrity
- **Audit trail** for compliance requirements

### Data Exchange

Enhanced data portability features:

```json
{
  "interoperability": {
    "ocf_version": "1.0",
    "schema_version": "2.0",
    "export_format": "ocf_compliant",
    "compatibility": {
      "legacy_schema": true,
      "ocf_standard": true,
      "industry_formats": ["carta", "capshare", "equityzen"]
    },
    "validation_level": "strict",
    "data_lineage": {
      "source_system": "cap_table_generator",
      "export_timestamp": "2023-01-01T12:00:00Z",
      "export_user": "admin"
    }
  }
}
```

## Migration Guide

### From Legacy Schema

The enhanced schema maintains backward compatibility:

1. **Existing JSON files** remain valid
2. **New fields are optional** with sensible defaults
3. **Gradual migration** supported through validation warnings
4. **Legacy field mapping** available for smooth transition

### Migration Steps

1. **Validate existing data** against new schema
2. **Address validation warnings** for OCF compliance
3. **Enhance metadata** with additional OCF fields
4. **Implement validation framework** for ongoing data integrity
5. **Update processing logic** to handle enhanced structures

### Example Migration

```json
// Legacy format (still supported)
{
  "event": {
    "event_id": "evt_001",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_name": "Alice Johnson",
      "security_class": "COMMON",
      "shares_issued": 10000000
    },
    "meta": {
      "created_at": "2023-01-01T00:00:00Z",
      "event_clock_seq": 0
    }
  }
}

// Enhanced OCF format
{
  "event": {
    "event_id": "evt_001",
    "event_type": "SecurityIssue",
    "transaction_type": "SECURITY_ISSUANCE",
    "company_id": "comp_001",
    "payload": {
      "transaction_data": {
        "holder_id": "stakeholder_001",
        "security_class": "COMMON",
        "shares_issued": 10000000
      },
      "affected_securities": ["security_001"],
      "affected_stakeholders": ["stakeholder_001"],
      "monetary_amounts": {"USD": 10000},
      "share_amounts": {"COMMON": 10000000}
    },
    "meta": {
      "source_doc_hash": "doc_founder_grant_2023",
      "created_by": "company_admin",
      "created_at": "2023-01-01T00:00:00Z",
      "event_clock_iso": "2023-01-01T00:00:00.000000Z",
      "event_clock_seq": 0,
      "transaction_type": "SECURITY_ISSUANCE",
      "effective_date": "2023-01-01",
      "status": "PROCESSED",
      "legal_review": true
    }
  }
}
```

## Implementation Notes

### Backward Compatibility

- All existing JSON files remain valid
- New fields are optional with sensible defaults
- Legacy field names are supported through mapping
- Gradual migration path available

### Extensibility

The schema supports future enhancements through:
- Additional security types and event types
- Extended metadata structures
- Custom validation rules
- Additional interoperability formats

### Performance Considerations

- Event processing remains deterministic
- Validation can be run incrementally
- Large datasets supported through streaming
- Caching strategies for frequently accessed data

This enhanced schema provides a robust foundation for cap table management that meets industry standards while maintaining the flexibility and power of the original system.

