# JSON Input Format - Comprehensive Examples

This document provides detailed JSON examples for each major instrument type and event type, demonstrating how to represent various investment scenarios in the Cap Table Generator.

## Table of Contents

1. [Event Type Examples](#event-type-examples)
2. [Security Class Examples](#security-class-examples)
3. [Advanced Feature Examples](#advanced-feature-examples)
4. [Complete Scenario Examples](#complete-scenario-examples)

## Event Type Examples

### RoundClose Examples

#### Basic Seed Round
```json
{
  "event": {
    "event_id": "evt_seed_round_close",
    "event_type": "RoundClose",
    "payload": {
      "round_name": "Seed Round",
      "round_date": "2023-01-15",
      "pre_money_valuation": 5000000,
      "new_money": 2000000,
      "post_money_valuation": 7000000,
      "price_per_share": 0.227,
      "currency": "USD",
      "params": [
        {"key": "esop_target_pct_post", "value": 0.15},
        {"key": "anti_dilution_type", "value": "broad_based_weighted_average"},
        {"key": "pro_rata_enabled", "value": true}
      ]
    },
    "meta": {
      "source_doc_hash": "doc_seed_round_2023",
      "created_by": "finance_ops",
      "created_at": "2023-01-15T10:00:00+00:00",
      "event_clock_iso": "2023-01-15T10:00:00.000000+00:00",
      "event_clock_seq": 3
    },
    "version": 1
  },
  "hash": "d4e5f6789012345678901234567890abcdef1234567890abcdef123456789",
  "tags": {}
}
```

#### Series A with Complex Terms
```json
{
  "event": {
    "event_id": "evt_series_a_round_close",
    "event_type": "RoundClose",
    "payload": {
      "round_name": "Series A",
      "round_date": "2023-06-01",
      "pre_money_valuation": 15000000,
      "new_money": 5000000,
      "post_money_valuation": 20000000,
      "price_per_share": 1.00,
      "currency": "USD",
      "params": [
        {"key": "esop_target_pct_post", "value": 0.15},
        {"key": "anti_dilution_type", "value": "broad_based_weighted_average"},
        {"key": "pro_rata_enabled", "value": true},
        {"key": "convertibles_convert", "value": true},
        {"key": "warrants_exercise", "value": false},
        {"key": "pay_to_play_enabled", "value": true},
        {"key": "redemption_rights", "value": false}
      ]
    },
    "meta": {
      "source_doc_hash": "doc_series_a_2023",
      "created_by": "finance_ops",
      "created_at": "2023-06-01T11:00:00+00:00",
      "event_clock_iso": "2023-06-01T11:00:00.000000+00:00",
      "event_clock_seq": 11
    },
    "version": 1
  },
  "hash": "12345678901234567890abcdef1234567890abcdef1234567890abcdef12",
  "tags": {}
}
```

### SecurityIssue Examples

#### Common Stock (Founder)
```json
{
  "event": {
    "event_id": "evt_founder_grant",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "founder_1",
      "holder_name": "Alice Johnson",
      "group": "Founders & ESOP",
      "security_class": "COMMON",
      "shares_issued": 10000000,
      "price_per_share": 0.001,
      "total_value": 10000,
      "vesting_schedule": {
        "type": "time_based",
        "cliff_months": 12,
        "vesting_months": 48,
        "vested_shares": 0,
        "acceleration_triggers": ["change_of_control", "termination_without_cause"]
      },
      "voting_rights": {
        "votes_per_share": 1.0,
        "class_voting": false,
        "protective_provisions": []
      }
    },
    "meta": {
      "source_doc_hash": "doc_founder_grant_2023",
      "created_by": "company_admin",
      "created_at": "2023-01-01T00:00:00+00:00",
      "event_clock_iso": "2023-01-01T00:00:00.000000+00:00",
      "event_clock_seq": 0
    },
    "version": 1
  },
  "hash": "a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456",
  "tags": {}
}
```

#### Preferred Stock (Series A)
```json
{
  "event": {
    "event_id": "evt_series_a_investment",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "series_a_investor_1",
      "holder_name": "Delta Ventures",
      "group": "Investors",
      "security_class": "PREFERRED",
      "security_series": "A",
      "investment_amount": 5000000,
      "price_per_share": 1.00,
      "liquidation_preference": {
        "multiple": 1.0,
        "participating": false,
        "cap": null,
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
        "conversion_price": null,
        "forced_conversion_threshold": 0.5
      },
      "voting_rights": {
        "votes_per_share": 1.0,
        "class_voting": true,
        "protective_provisions": ["new_securities", "option_pool_increase", "merger", "liquidation"]
      },
      "pro_rata_rights": {
        "enabled": true,
        "percentage": null,
        "super_pro_rata": false,
        "super_pro_rata_multiple": 1.5,
        "fixed_percentage_maintenance": false,
        "fixed_percentage": null
      },
      "dividend_rights": {
        "rate": 0.08,
        "cumulative": false,
        "pik": false
      }
    },
    "meta": {
      "source_doc_hash": "doc_series_a_2023",
      "created_by": "counsel",
      "created_at": "2023-06-01T11:05:00+00:00",
      "event_clock_iso": "2023-06-01T11:05:00.000000+00:00",
      "event_clock_seq": 12
    },
    "version": 1
  },
  "hash": "2345678901234567890abcdef1234567890abcdef1234567890abcdef123",
  "tags": {}
}
```

#### Participating Preferred Stock
```json
{
  "event": {
    "event_id": "evt_participating_pref",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "participating_investor",
      "holder_name": "Growth Capital Partners",
      "group": "Investors",
      "security_class": "PARTICIPATING_PREF",
      "security_series": "B",
      "investment_amount": 10000000,
      "price_per_share": 2.00,
      "liquidation_preference": {
        "multiple": 1.5,
        "participating": true,
        "cap": 3.0,
        "seniority": "senior"
      },
      "anti_dilution": {
        "type": "broad_based_weighted_average",
        "denominator_includes_pool": true,
        "denominator_includes_treasury": false,
        "adjustment_threshold": 0.1
      },
      "conversion_rights": {
        "automatic_conversion_triggers": ["qualified_ipo"],
        "conversion_ratio": 1.0,
        "conversion_price": null,
        "forced_conversion_threshold": 0.5
      },
      "voting_rights": {
        "votes_per_share": 1.0,
        "class_voting": true,
        "protective_provisions": ["new_securities", "option_pool_increase", "merger", "liquidation", "dividend_declaration"]
      },
      "pro_rata_rights": {
        "enabled": true,
        "percentage": null,
        "super_pro_rata": true,
        "super_pro_rata_multiple": 2.0,
        "fixed_percentage_maintenance": false,
        "fixed_percentage": null
      },
      "dividend_rights": {
        "rate": 0.10,
        "cumulative": true,
        "pik": true
      }
    },
    "meta": {
      "source_doc_hash": "doc_series_b_2023",
      "created_by": "counsel",
      "created_at": "2023-12-01T14:00:00+00:00",
      "event_clock_iso": "2023-12-01T14:00:00.000000+00:00",
      "event_clock_seq": 20
    },
    "version": 1
  },
  "hash": "345678901234567890abcdef1234567890abcdef1234567890abcdef1234",
  "tags": {}
}
```

#### Convertible Note
```json
{
  "event": {
    "event_id": "evt_convertible_note",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "bridge_note_1",
      "holder_name": "Gamma Lending",
      "group": "Investors",
      "security_class": "NOTE",
      "principal_amount": 300000,
      "interest_rate": 8.0,
      "maturity_date": "2024-03-01",
      "valuation_cap": 10000000,
      "discount_percentage": 15,
      "conversion_triggers": ["qualified_financing", "maturity", "liquidation_event"],
      "most_favored_nation": true,
      "warrant_coverage": 0.10,
      "warrant_exercise_price": 0.50,
      "warrant_expiration": "2030-01-01"
    },
    "meta": {
      "source_doc_hash": "doc_bridge_note_2023",
      "created_by": "counsel",
      "created_at": "2023-03-15T16:00:00+00:00",
      "event_clock_iso": "2023-03-15T16:00:00.000000+00:00",
      "event_clock_seq": 8
    },
    "version": 1
  },
  "hash": "89012345678901234567890abcdef1234567890abcdef1234567890abcde",
  "tags": {}
}
```

#### Pre-Money SAFE
```json
{
  "event": {
    "event_id": "evt_safe_pre_money",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "safe_investor_pre",
      "holder_name": "Early Stage Capital",
      "group": "Investors",
      "security_class": "SAFE_PRE",
      "investment_amount": 250000,
      "valuation_cap": 6000000,
      "discount_percentage": 20,
      "conversion_triggers": ["qualified_financing", "liquidation_event", "ipo"],
      "most_favored_nation": true,
      "is_post_money": false,
      "pro_rata_side_letter": true
    },
    "meta": {
      "source_doc_hash": "doc_safe_pre_2023",
      "created_by": "finance_ops",
      "created_at": "2023-02-15T12:00:00+00:00",
      "event_clock_iso": "2023-02-15T12:00:00.000000+00:00",
      "event_clock_seq": 4
    },
    "version": 1
  },
  "hash": "45678901234567890abcdef1234567890abcdef1234567890abcdef12345",
  "tags": {}
}
```

#### Post-Money SAFE
```json
{
  "event": {
    "event_id": "evt_safe_post_money",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "safe_investor_post",
      "holder_name": "Beta Capital",
      "group": "Investors",
      "security_class": "SAFE_POST",
      "investment_amount": 500000,
      "valuation_cap": 8000000,
      "discount_percentage": 20,
      "conversion_triggers": ["qualified_financing", "liquidation_event", "ipo"],
      "most_favored_nation": true,
      "is_post_money": true,
      "pro_rata_side_letter": false
    },
    "meta": {
      "source_doc_hash": "doc_safe_post_2023",
      "created_by": "finance_ops",
      "created_at": "2023-03-01T14:00:00+00:00",
      "event_clock_iso": "2023-03-01T14:00:00.000000+00:00",
      "event_clock_seq": 7
    },
    "version": 1
  },
  "hash": "789012345678901234567890abcdef1234567890abcdef1234567890abcd",
  "tags": {}
}
```

#### Stock Option (ISO)
```json
{
  "event": {
    "event_id": "evt_iso_grant",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "employee_1",
      "holder_name": "Sarah Chen",
      "group": "Direct shareholders",
      "security_class": "OPTION_ISO",
      "shares_issued": 100000,
      "strike_price": 0.227,
      "total_value": 22700,
      "vesting_schedule": {
        "type": "time_based",
        "cliff_months": 12,
        "vesting_months": 48,
        "vested_shares": 0,
        "acceleration_triggers": ["change_of_control", "termination_without_cause"]
      },
      "expiration_date": "2033-01-15",
      "early_exercise": true,
      "net_exercise": true
    },
    "meta": {
      "source_doc_hash": "doc_employee_grant_2023",
      "created_by": "company_admin",
      "created_at": "2023-02-01T09:00:00+00:00",
      "event_clock_iso": "2023-02-01T09:00:00.000000+00:00",
      "event_clock_seq": 5
    },
    "version": 1
  },
  "hash": "f6789012345678901234567890abcdef1234567890abcdef1234567890ab",
  "tags": {}
}
```

#### Restricted Stock Award (RSA)
```json
{
  "event": {
    "event_id": "evt_rsa_grant",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "rsa_holder_1",
      "holder_name": "Early Employee",
      "group": "Direct shareholders",
      "security_class": "RSA",
      "shares_issued": 75000,
      "price_per_share": 0.001,
      "total_value": 75,
      "vesting_schedule": {
        "type": "time_based",
        "cliff_months": 12,
        "vesting_months": 48,
        "vested_shares": 0,
        "acceleration_triggers": ["change_of_control", "termination_without_cause"]
      },
      "repurchase_rights": true,
      "repurchase_price": 0.001,
      "83b_election": true
    },
    "meta": {
      "source_doc_hash": "doc_rsa_grant_2023",
      "created_by": "company_admin",
      "created_at": "2023-04-15T14:00:00+00:00",
      "event_clock_iso": "2023-04-15T14:00:00.000000+00:00",
      "event_clock_seq": 10
    },
    "version": 1
  },
  "hash": "012345678901234567890abcdef1234567890abcdef1234567890abcdef1",
  "tags": {}
}
```

#### Restricted Stock Unit (RSU)
```json
{
  "event": {
    "event_id": "evt_rsu_grant",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "employee_2",
      "holder_name": "John Doe",
      "group": "Direct shareholders",
      "security_class": "RSU",
      "shares_issued": 50000,
      "price_per_share": 0.00,
      "total_value": 0,
      "vesting_schedule": {
        "type": "time_based",
        "cliff_months": 12,
        "vesting_months": 48,
        "vested_shares": 0,
        "acceleration_triggers": ["change_of_control", "termination_without_cause"]
      },
      "settlement_method": "net_share_settlement",
      "tax_withholding_rate": 0.22
    },
    "meta": {
      "source_doc_hash": "doc_rsu_grant_2023",
      "created_by": "company_admin",
      "created_at": "2023-07-01T09:00:00+00:00",
      "event_clock_iso": "2023-07-01T09:00:00.000000+00:00",
      "event_clock_seq": 14
    },
    "version": 1
  },
  "hash": "45678901234567890abcdef1234567890abcdef1234567890abcdef12345",
  "tags": {}
}
```

#### Stock Appreciation Rights (SAR)
```json
{
  "event": {
    "event_id": "evt_sar_grant",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "sar_holder_1",
      "holder_name": "Executive",
      "group": "Direct shareholders",
      "security_class": "SAR",
      "shares_issued": 100000,
      "base_price": 1.00,
      "total_value": 0,
      "vesting_schedule": {
        "type": "time_based",
        "cliff_months": 12,
        "vesting_months": 48,
        "vested_shares": 0,
        "acceleration_triggers": ["change_of_control", "termination_without_cause"]
      },
      "settlement_method": "cash_settlement",
      "appreciation_calculation": "market_price_minus_base_price"
    },
    "meta": {
      "source_doc_hash": "doc_sar_grant_2023",
      "created_by": "company_admin",
      "created_at": "2023-08-01T10:00:00+00:00",
      "event_clock_iso": "2023-08-01T10:00:00.000000+00:00",
      "event_clock_seq": 15
    },
    "version": 1
  },
  "hash": "5678901234567890abcdef1234567890abcdef1234567890abcdef123456",
  "tags": {}
}
```

#### Warrant
```json
{
  "event": {
    "event_id": "evt_warrant_grant",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "warrant_holder_1",
      "holder_name": "Strategic Partner",
      "group": "Investors",
      "security_class": "WARRANT",
      "warrant_shares": 200000,
      "exercise_price": 0.50,
      "expiration_date": "2030-01-01",
      "exercise_triggers": ["qualified_financing", "liquidation_event"],
      "coverage_percentage": 10,
      "net_exercise": true,
      "anti_dilution": {
        "type": "broad_based_weighted_average",
        "denominator_includes_pool": true,
        "denominator_includes_treasury": false,
        "adjustment_threshold": 0.1
      }
    },
    "meta": {
      "source_doc_hash": "doc_warrant_2023",
      "created_by": "counsel",
      "created_at": "2023-04-01T12:00:00+00:00",
      "event_clock_iso": "2023-04-01T12:00:00.000000+00:00",
      "event_clock_seq": 9
    },
    "version": 1
  },
  "hash": "9012345678901234567890abcdef1234567890abcdef1234567890abcdef",
  "tags": {}
}
```

#### Pool Increase
```json
{
  "event": {
    "event_id": "evt_pool_increase",
    "event_type": "PoolIncrease",
    "payload": {
      "pool_name": "ESOP",
      "holder_name": "Employee Stock Option Pool",
      "group": "Founders & ESOP",
      "shares_added": 2000000,
      "total_pool_size": 2000000,
      "pool_percentage": 9.09,
      "allocation_method": "pre_money"
    },
    "meta": {
      "source_doc_hash": "doc_esop_setup_2023",
      "created_by": "company_admin",
      "created_at": "2023-01-01T00:10:00+00:00",
      "event_clock_iso": "2023-01-01T00:10:00.000000+00:00",
      "event_clock_seq": 2
    },
    "version": 1
  },
  "hash": "c3d4e5f6789012345678901234567890abcdef1234567890abcdef12345678",
  "tags": {}
}
```

### Exercise Examples

#### Option Exercise
```json
{
  "event": {
    "event_id": "evt_option_exercise",
    "event_type": "Exercise",
    "payload": {
      "holder_id": "employee_1",
      "holder_name": "Sarah Chen",
      "security_class": "OPTION_ISO",
      "shares_exercised": 25000,
      "exercise_price": 0.227,
      "exercise_date": "2023-08-01",
      "net_exercise": true,
      "tax_withholding_shares": 5000
    },
    "meta": {
      "source_doc_hash": "doc_option_exercise_2023",
      "created_by": "company_admin",
      "created_at": "2023-08-01T14:00:00+00:00",
      "event_clock_iso": "2023-08-01T14:00:00.000000+00:00",
      "event_clock_seq": 16
    },
    "version": 1
  },
  "hash": "6789012345678901234567890abcdef1234567890abcdef1234567890abc",
  "tags": {}
}
```

#### Warrant Exercise
```json
{
  "event": {
    "event_id": "evt_warrant_exercise",
    "event_type": "Exercise",
    "payload": {
      "holder_id": "warrant_holder_1",
      "holder_name": "Strategic Partner",
      "security_class": "WARRANT",
      "shares_exercised": 100000,
      "exercise_price": 0.50,
      "exercise_date": "2023-09-01",
      "net_exercise": false,
      "cash_payment": 50000
    },
    "meta": {
      "source_doc_hash": "doc_warrant_exercise_2023",
      "created_by": "counsel",
      "created_at": "2023-09-01T10:00:00+00:00",
      "event_clock_iso": "2023-09-01T10:00:00.000000+00:00",
      "event_clock_seq": 17
    },
    "version": 1
  },
  "hash": "789012345678901234567890abcdef1234567890abcdef1234567890abcd",
  "tags": {}
}
```

### Conversion Examples

#### SAFE Conversion
```json
{
  "event": {
    "event_id": "evt_safe_conversion",
    "event_type": "Conversion",
    "payload": {
      "holder_id": "safe_investor_post",
      "holder_name": "Beta Capital",
      "security_class_from": "SAFE_POST",
      "security_class_to": "PREFERRED",
      "security_series": "A",
      "conversion_price": 1.00,
      "conversion_ratio": 1.0,
      "conversion_triggers": ["qualified_financing"],
      "converted_shares": 500000
    },
    "meta": {
      "source_doc_hash": "doc_safe_conversion_2023",
      "created_by": "finance_ops",
      "created_at": "2023-06-01T11:15:00+00:00",
      "event_clock_iso": "2023-06-01T11:15:00.000000+00:00",
      "event_clock_seq": 13
    },
    "version": 1
  },
  "hash": "89012345678901234567890abcdef1234567890abcdef1234567890abcde",
  "tags": {}
}
```

#### Note Conversion
```json
{
  "event": {
    "event_id": "evt_note_conversion",
    "event_type": "Conversion",
    "payload": {
      "holder_id": "bridge_note_1",
      "holder_name": "Gamma Lending",
      "security_class_from": "NOTE",
      "security_class_to": "PREFERRED",
      "security_series": "A",
      "conversion_price": 1.00,
      "conversion_ratio": 1.0,
      "conversion_triggers": ["qualified_financing"],
      "accrued_interest": 12000,
      "converted_shares": 312000
    },
    "meta": {
      "source_doc_hash": "doc_note_conversion_2023",
      "created_by": "finance_ops",
      "created_at": "2023-06-01T11:20:00+00:00",
      "event_clock_iso": "2023-06-01T11:20:00.000000+00:00",
      "event_clock_seq": 14
    },
    "version": 1
  },
  "hash": "9012345678901234567890abcdef1234567890abcdef1234567890abcdef",
  "tags": {}
}
```

### Transfer Examples

#### Secondary Sale
```json
{
  "event": {
    "event_id": "evt_secondary_sale",
    "event_type": "Transfer",
    "payload": {
      "from_holder": "founder_1",
      "to_holder": "secondary_buyer_1",
      "security_class": "COMMON",
      "shares_transferred": 500000,
      "transfer_price": 2.50,
      "transfer_type": "secondary",
      "transfer_date": "2023-10-01",
      "restrictions": ["lockup_period_6_months"]
    },
    "meta": {
      "source_doc_hash": "doc_secondary_sale_2023",
      "created_by": "counsel",
      "created_at": "2023-10-01T15:00:00+00:00",
      "event_clock_iso": "2023-10-01T15:00:00.000000+00:00",
      "event_clock_seq": 18
    },
    "version": 1
  },
  "hash": "012345678901234567890abcdef1234567890abcdef1234567890abcdef1",
  "tags": {}
}
```

### Repurchase Examples

#### Company Repurchase
```json
{
  "event": {
    "event_id": "evt_company_repurchase",
    "event_type": "Repurchase",
    "payload": {
      "holder_id": "employee_3",
      "holder_name": "Former Employee",
      "security_class": "COMMON",
      "shares_repurchased": 10000,
      "repurchase_price": 1.50,
      "repurchase_reason": "termination",
      "vesting_acceleration": false
    },
    "meta": {
      "source_doc_hash": "doc_repurchase_2023",
      "created_by": "company_admin",
      "created_at": "2023-11-01T16:00:00+00:00",
      "event_clock_iso": "2023-11-01T16:00:00.000000+00:00",
      "event_clock_seq": 19
    },
    "version": 1
  },
  "hash": "12345678901234567890abcdef1234567890abcdef1234567890abcdef12",
  "tags": {}
}
```

### Split Examples

#### Stock Split
```json
{
  "event": {
    "event_id": "evt_stock_split",
    "event_type": "Split",
    "payload": {
      "split_ratio": 2.0,
      "security_class": "COMMON",
      "split_date": "2023-12-01",
      "adjustment_factor": 0.5
    },
    "meta": {
      "source_doc_hash": "doc_stock_split_2023",
      "created_by": "company_admin",
      "created_at": "2023-12-01T09:00:00+00:00",
      "event_clock_iso": "2023-12-01T09:00:00.000000+00:00",
      "event_clock_seq": 21
    },
    "version": 1
  },
  "hash": "2345678901234567890abcdef1234567890abcdef1234567890abcdef123",
  "tags": {}
}
```

### Change of Control Examples

#### Acquisition
```json
{
  "event": {
    "event_id": "evt_acquisition",
    "event_type": "ChangeOfControl",
    "payload": {
      "transaction_type": "acquisition",
      "transaction_value": 100000000,
      "per_share_value": 10.00,
      "acquirer_name": "Strategic Acquirer Inc.",
      "transaction_date": "2024-01-15",
      "acceleration_triggers": ["change_of_control", "termination_without_cause"],
      "liquidation_preference_payment": true
    },
    "meta": {
      "source_doc_hash": "doc_acquisition_2024",
      "created_by": "counsel",
      "created_at": "2024-01-15T10:00:00+00:00",
      "event_clock_iso": "2024-01-15T10:00:00.000000+00:00",
      "event_clock_seq": 22
    },
    "version": 1
  },
  "hash": "345678901234567890abcdef1234567890abcdef1234567890abcdef1234",
  "tags": {}
}
```

## Advanced Feature Examples

### Anti-Dilution Protection

#### Full-Ratchet Anti-Dilution
```json
{
  "event": {
    "event_id": "evt_down_round",
    "event_type": "RoundClose",
    "payload": {
      "round_name": "Series B (Down Round)",
      "round_date": "2023-09-01",
      "pre_money_valuation": 8000000,
      "new_money": 2000000,
      "post_money_valuation": 10000000,
      "price_per_share": 0.50,
      "currency": "USD",
      "params": [
        {"key": "anti_dilution_type", "value": "full_ratchet"},
        {"key": "pay_to_play_enabled", "value": true}
      ]
    },
    "meta": {
      "source_doc_hash": "doc_down_round_2023",
      "created_by": "finance_ops",
      "created_at": "2023-09-01T11:00:00+00:00",
      "event_clock_iso": "2023-09-01T11:00:00.000000+00:00",
      "event_clock_seq": 18
    },
    "version": 1
  },
  "hash": "45678901234567890abcdef1234567890abcdef1234567890abcdef12345",
  "tags": {}
}
```

### Pay-to-Play Provisions

#### Non-Participating Investor Conversion
```json
{
  "event": {
    "event_id": "evt_pay_to_play_conversion",
    "event_type": "Conversion",
    "payload": {
      "holder_id": "series_a_investor_2",
      "holder_name": "Non-Participating VC",
      "security_class_from": "PREFERRED",
      "security_class_to": "COMMON",
      "security_series": "A",
      "conversion_price": 0.50,
      "conversion_ratio": 1.0,
      "conversion_triggers": ["pay_to_play_provision"],
      "converted_shares": 1000000,
      "reason": "non_participation_in_down_round"
    },
    "meta": {
      "source_doc_hash": "doc_pay_to_play_2023",
      "created_by": "counsel",
      "created_at": "2023-09-01T11:30:00+00:00",
      "event_clock_iso": "2023-09-01T11:30:00.000000+00:00",
      "event_clock_seq": 19
    },
    "version": 1
  },
  "hash": "5678901234567890abcdef1234567890abcdef1234567890abcdef123456",
  "tags": {}
}
```

### Super Pro Rata Rights

#### Super Pro Rata Exercise
```json
{
  "event": {
    "event_id": "evt_super_pro_rata",
    "event_type": "SecurityIssue",
    "payload": {
      "holder_id": "super_pro_rata_investor",
      "holder_name": "Lead Investor",
      "group": "Investors",
      "security_class": "PREFERRED",
      "security_series": "C",
      "investment_amount": 15000000,
      "price_per_share": 3.00,
      "pro_rata_rights": {
        "enabled": true,
        "percentage": null,
        "super_pro_rata": true,
        "super_pro_rata_multiple": 2.0,
        "fixed_percentage_maintenance": false,
        "fixed_percentage": null
      },
      "liquidation_preference": {
        "multiple": 1.0,
        "participating": false,
        "cap": null,
        "seniority": "pari_passu"
      }
    },
    "meta": {
      "source_doc_hash": "doc_super_pro_rata_2023",
      "created_by": "counsel",
      "created_at": "2023-12-15T14:00:00+00:00",
      "event_clock_iso": "2023-12-15T14:00:00.000000+00:00",
      "event_clock_seq": 23
    },
    "version": 1
  },
  "hash": "6789012345678901234567890abcdef1234567890abcdef1234567890abc",
  "tags": {}
}
```

## Complete Scenario Examples

### Scenario 1: Founder-Only Company Setup

```json
[
  {
    "event": {
      "event_id": "evt_founder_1",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "founder_1",
        "holder_name": "Alice Johnson",
        "group": "Founders & ESOP",
        "security_class": "COMMON",
        "shares_issued": 10000000,
        "price_per_share": 0.001,
        "total_value": 10000,
        "vesting_schedule": {
          "type": "time_based",
          "cliff_months": 12,
          "vesting_months": 48,
          "vested_shares": 0
        }
      },
      "meta": {
        "source_doc_hash": "doc_founder_grant_2023",
        "created_by": "company_admin",
        "created_at": "2023-01-01T00:00:00+00:00",
        "event_clock_iso": "2023-01-01T00:00:00.000000+00:00",
        "event_clock_seq": 0
      },
      "version": 1
    },
    "hash": "a1b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef123456",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_founder_2",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "founder_2",
        "holder_name": "Bob Smith",
        "group": "Founders & ESOP",
        "security_class": "COMMON",
        "shares_issued": 10000000,
        "price_per_share": 0.001,
        "total_value": 10000,
        "vesting_schedule": {
          "type": "time_based",
          "cliff_months": 12,
          "vesting_months": 48,
          "vested_shares": 0
        }
      },
      "meta": {
        "source_doc_hash": "doc_founder_grant_2023",
        "created_by": "company_admin",
        "created_at": "2023-01-01T00:05:00+00:00",
        "event_clock_iso": "2023-01-01T00:05:00.000000+00:00",
        "event_clock_seq": 1
      },
      "version": 1
    },
    "hash": "b2c3d4e5f6789012345678901234567890abcdef1234567890abcdef1234567",
    "tags": {}
  }
]
```

### Scenario 2: Seed Round with SAFEs and Notes

```json
[
  {
    "event": {
      "event_id": "evt_seed_round",
      "event_type": "RoundClose",
      "payload": {
        "round_name": "Seed Round",
        "round_date": "2023-01-15",
        "pre_money_valuation": 5000000,
        "new_money": 2000000,
        "post_money_valuation": 7000000,
        "price_per_share": 0.227,
        "currency": "USD"
      },
      "meta": {
        "source_doc_hash": "doc_seed_round_2023",
        "created_by": "finance_ops",
        "created_at": "2023-01-15T10:00:00+00:00",
        "event_clock_iso": "2023-01-15T10:00:00.000000+00:00",
        "event_clock_seq": 3
      },
      "version": 1
    },
    "hash": "d4e5f6789012345678901234567890abcdef1234567890abcdef123456789",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_seed_investor",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "seed_investor_1",
        "holder_name": "Acme Ventures",
        "group": "Investors",
        "security_class": "PREFERRED",
        "security_series": "SEED",
        "investment_amount": 2000000,
        "price_per_share": 0.227,
        "liquidation_preference": {
          "multiple": 1.0,
          "participating": false
        }
      },
      "meta": {
        "source_doc_hash": "doc_seed_round_2023",
        "created_by": "counsel",
        "created_at": "2023-01-15T10:05:00+00:00",
        "event_clock_iso": "2023-01-15T10:05:00.000000+00:00",
        "event_clock_seq": 4
      },
      "version": 1
    },
    "hash": "e5f6789012345678901234567890abcdef1234567890abcdef1234567890a",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_safe_investment",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "safe_investor_1",
        "holder_name": "Beta Capital",
        "group": "Investors",
        "security_class": "SAFE_POST",
        "investment_amount": 500000,
        "valuation_cap": 8000000,
        "discount_percentage": 20,
        "conversion_triggers": ["qualified_financing", "liquidation_event", "ipo"],
        "is_post_money": true
      },
      "meta": {
        "source_doc_hash": "doc_safe_2023",
        "created_by": "finance_ops",
        "created_at": "2023-03-01T14:00:00+00:00",
        "event_clock_iso": "2023-03-01T14:00:00.000000+00:00",
        "event_clock_seq": 7
      },
      "version": 1
    },
    "hash": "789012345678901234567890abcdef1234567890abcdef1234567890abcd",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_bridge_note",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "bridge_note_1",
        "holder_name": "Gamma Lending",
        "group": "Investors",
        "security_class": "NOTE",
        "principal_amount": 300000,
        "interest_rate": 8.0,
        "maturity_date": "2024-03-01",
        "valuation_cap": 10000000,
        "discount_percentage": 15,
        "conversion_triggers": ["qualified_financing", "maturity", "liquidation_event"]
      },
      "meta": {
        "source_doc_hash": "doc_bridge_note_2023",
        "created_by": "counsel",
        "created_at": "2023-03-15T16:00:00+00:00",
        "event_clock_iso": "2023-03-15T16:00:00.000000+00:00",
        "event_clock_seq": 8
      },
      "version": 1
    },
    "hash": "89012345678901234567890abcdef1234567890abcdef1234567890abcde",
    "tags": {}
  }
]
```

### Scenario 3: Series A with Conversions

```json
[
  {
    "event": {
      "event_id": "evt_series_a_round",
      "event_type": "RoundClose",
      "payload": {
        "round_name": "Series A",
        "round_date": "2023-06-01",
        "pre_money_valuation": 15000000,
        "new_money": 5000000,
        "post_money_valuation": 20000000,
        "price_per_share": 1.00,
        "currency": "USD",
        "params": [
          {"key": "convertibles_convert", "value": true},
          {"key": "warrants_exercise", "value": false}
        ]
      },
      "meta": {
        "source_doc_hash": "doc_series_a_2023",
        "created_by": "finance_ops",
        "created_at": "2023-06-01T11:00:00+00:00",
        "event_clock_iso": "2023-06-01T11:00:00.000000+00:00",
        "event_clock_seq": 11
      },
      "version": 1
    },
    "hash": "12345678901234567890abcdef1234567890abcdef1234567890abcdef12",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_series_a_investor",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "series_a_investor_1",
        "holder_name": "Delta Ventures",
        "group": "Investors",
        "security_class": "PREFERRED",
        "security_series": "A",
        "investment_amount": 5000000,
        "price_per_share": 1.00,
        "liquidation_preference": {
          "multiple": 1.0,
          "participating": false
        },
        "pro_rata_rights": {
          "enabled": true
        }
      },
      "meta": {
        "source_doc_hash": "doc_series_a_2023",
        "created_by": "counsel",
        "created_at": "2023-06-01T11:05:00+00:00",
        "event_clock_iso": "2023-06-01T11:05:00.000000+00:00",
        "event_clock_seq": 12
      },
      "version": 1
    },
    "hash": "2345678901234567890abcdef1234567890abcdef1234567890abcdef123",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_safe_conversion",
      "event_type": "Conversion",
      "payload": {
        "holder_id": "safe_investor_1",
        "holder_name": "Beta Capital",
        "security_class_from": "SAFE_POST",
        "security_class_to": "PREFERRED",
        "security_series": "A",
        "conversion_price": 1.00,
        "conversion_triggers": ["qualified_financing"],
        "converted_shares": 500000
      },
      "meta": {
        "source_doc_hash": "doc_safe_conversion_2023",
        "created_by": "finance_ops",
        "created_at": "2023-06-01T11:15:00+00:00",
        "event_clock_iso": "2023-06-01T11:15:00.000000+00:00",
        "event_clock_seq": 13
      },
      "version": 1
    },
    "hash": "89012345678901234567890abcdef1234567890abcdef1234567890abcde",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_note_conversion",
      "event_type": "Conversion",
      "payload": {
        "holder_id": "bridge_note_1",
        "holder_name": "Gamma Lending",
        "security_class_from": "NOTE",
        "security_class_to": "PREFERRED",
        "security_series": "A",
        "conversion_price": 1.00,
        "conversion_triggers": ["qualified_financing"],
        "accrued_interest": 12000,
        "converted_shares": 312000
      },
      "meta": {
        "source_doc_hash": "doc_note_conversion_2023",
        "created_by": "finance_ops",
        "created_at": "2023-06-01T11:20:00+00:00",
        "event_clock_iso": "2023-06-01T11:20:00.000000+00:00",
        "event_clock_seq": 14
      },
      "version": 1
    },
    "hash": "9012345678901234567890abcdef1234567890abcdef1234567890abcdef",
    "tags": {}
  }
]
```

### Scenario 4: Secondary Transaction

```json
[
  {
    "event": {
      "event_id": "evt_secondary_transfer",
      "event_type": "Transfer",
      "payload": {
        "from_holder": "founder_1",
        "to_holder": "secondary_buyer_1",
        "security_class": "COMMON",
        "shares_transferred": 500000,
        "transfer_price": 2.50,
        "transfer_type": "secondary",
        "transfer_date": "2023-10-01"
      },
      "meta": {
        "source_doc_hash": "doc_secondary_sale_2023",
        "created_by": "counsel",
        "created_at": "2023-10-01T15:00:00+00:00",
        "event_clock_iso": "2023-10-01T15:00:00.000000+00:00",
        "event_clock_seq": 18
      },
      "version": 1
    },
    "hash": "012345678901234567890abcdef1234567890abcdef1234567890abcdef1",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_tender_offer",
      "event_type": "TenderOffer",
      "payload": {
        "offer_price": 3.00,
        "security_class": "COMMON",
        "max_shares": 1000000,
        "offer_period_start": "2023-10-01",
        "offer_period_end": "2023-10-31",
        "proration_factor": 0.75
      },
      "meta": {
        "source_doc_hash": "doc_tender_offer_2023",
        "created_by": "finance_ops",
        "created_at": "2023-10-01T16:00:00+00:00",
        "event_clock_iso": "2023-10-01T16:00:00.000000+00:00",
        "event_clock_seq": 19
      },
      "version": 1
    },
    "hash": "12345678901234567890abcdef1234567890abcdef1234567890abcdef12",
    "tags": {}
  }
]
```

### Scenario 5: Change of Control

```json
[
  {
    "event": {
      "event_id": "evt_acquisition",
      "event_type": "ChangeOfControl",
      "payload": {
        "transaction_type": "acquisition",
        "transaction_value": 100000000,
        "per_share_value": 10.00,
        "acquirer_name": "Strategic Acquirer Inc.",
        "transaction_date": "2024-01-15",
        "acceleration_triggers": ["change_of_control", "termination_without_cause"],
        "liquidation_preference_payment": true
      },
      "meta": {
        "source_doc_hash": "doc_acquisition_2024",
        "created_by": "counsel",
        "created_at": "2024-01-15T10:00:00+00:00",
        "event_clock_iso": "2024-01-15T10:00:00.000000+00:00",
        "event_clock_seq": 22
      },
      "version": 1
    },
    "hash": "345678901234567890abcdef1234567890abcdef1234567890abcdef1234",
    "tags": {}
  }
]
```

These comprehensive examples demonstrate how to represent various investment scenarios using the JSON input format. Each example includes all necessary fields and follows the established schema structure for consistent processing by the Cap Table Generator.
