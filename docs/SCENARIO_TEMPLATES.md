# Cap Table Scenario Templates

This document provides complete, ready-to-use JSON templates for common cap table scenarios. These templates can be used as starting points for modeling various investment situations.

## Table of Contents

1. [Founder Setup](#founder-setup)
2. [Seed Round](#seed-round)
3. [Series A Round](#series-a-round)
4. [Series B with Complex Terms](#series-b-with-complex-terms)
5. [Bridge Financing](#bridge-financing)
6. [Secondary Transactions](#secondary-transactions)
7. [Employee Equity Programs](#employee-equity-programs)
8. [Change of Control](#change-of-control)
9. [Down Round with Pay-to-Play](#down-round-with-pay-to-play)
10. [Multi-Round Growth Company](#multi-round-growth-company)

## Founder Setup

### Basic Two-Founder Company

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
          "vested_shares": 0,
          "acceleration_triggers": ["change_of_control", "termination_without_cause"]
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
          "vested_shares": 0,
          "acceleration_triggers": ["change_of_control", "termination_without_cause"]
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
  },
  {
    "event": {
      "event_id": "evt_initial_esop",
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
]
```

## Seed Round

### Seed Round with Angel Investors

```json
[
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
  },
  {
    "event": {
      "event_id": "evt_seed_investor_1",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "seed_investor_1",
        "holder_name": "Acme Ventures",
        "group": "Investors",
        "security_class": "PREFERRED",
        "security_series": "SEED",
        "investment_amount": 1500000,
        "price_per_share": 0.227,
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
        "pro_rata_rights": {
          "enabled": true,
          "percentage": null,
          "super_pro_rata": false,
          "super_pro_rata_multiple": 1.5,
          "fixed_percentage_maintenance": false,
          "fixed_percentage": null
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
      "event_id": "evt_seed_investor_2",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "seed_investor_2",
        "holder_name": "Angel Investor Group",
        "group": "Investors",
        "security_class": "PREFERRED",
        "security_series": "SEED",
        "investment_amount": 500000,
        "price_per_share": 0.227,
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
        "pro_rata_rights": {
          "enabled": false,
          "percentage": null,
          "super_pro_rata": false,
          "super_pro_rata_multiple": 1.5,
          "fixed_percentage_maintenance": false,
          "fixed_percentage": null
        }
      },
      "meta": {
        "source_doc_hash": "doc_seed_round_2023",
        "created_by": "counsel",
        "created_at": "2023-01-15T10:10:00+00:00",
        "event_clock_iso": "2023-01-15T10:10:00.000000+00:00",
        "event_clock_seq": 5
      },
      "version": 1
    },
    "hash": "f6789012345678901234567890abcdef1234567890abcdef1234567890ab",
    "tags": {}
  }
]
```

## Series A Round

### Series A with Convertible Conversions

```json
[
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
      "event_id": "evt_series_a_lead",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "series_a_lead",
        "holder_name": "Delta Ventures",
        "group": "Investors",
        "security_class": "PREFERRED",
        "security_series": "A",
        "investment_amount": 3000000,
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
          "super_pro_rata": true,
          "super_pro_rata_multiple": 2.0,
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
  },
  {
    "event": {
      "event_id": "evt_series_a_co_investor",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "series_a_co_investor",
        "holder_name": "Growth Capital Partners",
        "group": "Investors",
        "security_class": "PREFERRED",
        "security_series": "A",
        "investment_amount": 2000000,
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
        "created_at": "2023-06-01T11:10:00+00:00",
        "event_clock_iso": "2023-06-01T11:10:00.000000+00:00",
        "event_clock_seq": 13
      },
      "version": 1
    },
    "hash": "345678901234567890abcdef1234567890abcdef1234567890abcdef1234",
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
        "conversion_ratio": 1.0,
        "conversion_triggers": ["qualified_financing"],
        "converted_shares": 500000
      },
      "meta": {
        "source_doc_hash": "doc_safe_conversion_2023",
        "created_by": "finance_ops",
        "created_at": "2023-06-01T11:15:00+00:00",
        "event_clock_iso": "2023-06-01T11:15:00.000000+00:00",
        "event_clock_seq": 14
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
        "event_clock_seq": 15
      },
      "version": 1
    },
    "hash": "9012345678901234567890abcdef1234567890abcdef1234567890abcdef",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_series_a_esop_increase",
      "event_type": "PoolIncrease",
      "payload": {
        "pool_name": "ESOP",
        "holder_name": "Employee Stock Option Pool",
        "group": "Founders & ESOP",
        "shares_added": 1000000,
        "total_pool_size": 3000000,
        "pool_percentage": 15.0,
        "allocation_method": "post_money"
      },
      "meta": {
        "source_doc_hash": "doc_series_a_2023",
        "created_by": "company_admin",
        "created_at": "2023-06-01T11:25:00+00:00",
        "event_clock_iso": "2023-06-01T11:25:00.000000+00:00",
        "event_clock_seq": 16
      },
      "version": 1
    },
    "hash": "45678901234567890abcdef1234567890abcdef1234567890abcdef12345",
    "tags": {}
  }
]
```

## Series B with Complex Terms

### Series B with Participating Preferred

```json
[
  {
    "event": {
      "event_id": "evt_series_b_round_close",
      "event_type": "RoundClose",
      "payload": {
        "round_name": "Series B",
        "round_date": "2023-12-01",
        "pre_money_valuation": 40000000,
        "new_money": 10000000,
        "post_money_valuation": 50000000,
        "price_per_share": 2.00,
        "currency": "USD",
        "params": [
          {"key": "esop_target_pct_post", "value": 0.12},
          {"key": "anti_dilution_type", "value": "broad_based_weighted_average"},
          {"key": "pro_rata_enabled", "value": true},
          {"key": "convertibles_convert", "value": false},
          {"key": "warrants_exercise", "value": false},
          {"key": "pay_to_play_enabled", "value": true}
        ]
      },
      "meta": {
        "source_doc_hash": "doc_series_b_2023",
        "created_by": "finance_ops",
        "created_at": "2023-12-01T14:00:00+00:00",
        "event_clock_iso": "2023-12-01T14:00:00.000000+00:00",
        "event_clock_seq": 20
      },
      "version": 1
    },
    "hash": "5678901234567890abcdef1234567890abcdef1234567890abcdef123456",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_series_b_lead",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "series_b_lead",
        "holder_name": "Growth Capital Partners",
        "group": "Investors",
        "security_class": "PARTICIPATING_PREF",
        "security_series": "B",
        "investment_amount": 6000000,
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
        },
        "redemption_rights": {
          "enabled": true,
          "redemption_date": "2028-12-01",
          "redemption_price": 2.00
        }
      },
      "meta": {
        "source_doc_hash": "doc_series_b_2023",
        "created_by": "counsel",
        "created_at": "2023-12-01T14:05:00+00:00",
        "event_clock_iso": "2023-12-01T14:05:00.000000+00:00",
        "event_clock_seq": 21
      },
      "version": 1
    },
    "hash": "6789012345678901234567890abcdef1234567890abcdef1234567890abc",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_series_b_co_investor",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "series_b_co_investor",
        "holder_name": "Strategic Investor Corp",
        "group": "Investors",
        "security_class": "PREFERRED",
        "security_series": "B",
        "investment_amount": 4000000,
        "price_per_share": 2.00,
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
        "source_doc_hash": "doc_series_b_2023",
        "created_by": "counsel",
        "created_at": "2023-12-01T14:10:00+00:00",
        "event_clock_iso": "2023-12-01T14:10:00.000000+00:00",
        "event_clock_seq": 22
      },
      "version": 1
    },
    "hash": "789012345678901234567890abcdef1234567890abcdef1234567890abcd",
    "tags": {}
  }
]
```

## Bridge Financing

### Bridge Note with Warrant Coverage

```json
[
  {
    "event": {
      "event_id": "evt_bridge_note",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "bridge_lender",
        "holder_name": "Bridge Capital LLC",
        "group": "Investors",
        "security_class": "NOTE",
        "principal_amount": 2000000,
        "interest_rate": 12.0,
        "maturity_date": "2024-06-01",
        "valuation_cap": 25000000,
        "discount_percentage": 20,
        "conversion_triggers": ["qualified_financing", "maturity", "liquidation_event"],
        "most_favored_nation": true,
        "warrant_coverage": 0.15,
        "warrant_exercise_price": 1.50,
        "warrant_expiration": "2030-06-01"
      },
      "meta": {
        "source_doc_hash": "doc_bridge_note_2023",
        "created_by": "counsel",
        "created_at": "2023-09-01T16:00:00+00:00",
        "event_clock_iso": "2023-09-01T16:00:00.000000+00:00",
        "event_clock_seq": 18
      },
      "version": 1
    },
    "hash": "89012345678901234567890abcdef1234567890abcdef1234567890abcde",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_bridge_warrant",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "bridge_warrant_holder",
        "holder_name": "Bridge Capital LLC",
        "group": "Investors",
        "security_class": "WARRANT",
        "warrant_shares": 200000,
        "exercise_price": 1.50,
        "expiration_date": "2030-06-01",
        "exercise_triggers": ["qualified_financing", "liquidation_event"],
        "coverage_percentage": 15,
        "net_exercise": true,
        "anti_dilution": {
          "type": "broad_based_weighted_average",
          "denominator_includes_pool": true,
          "denominator_includes_treasury": false,
          "adjustment_threshold": 0.1
        }
      },
      "meta": {
        "source_doc_hash": "doc_bridge_warrant_2023",
        "created_by": "counsel",
        "created_at": "2023-09-01T16:05:00+00:00",
        "event_clock_iso": "2023-09-01T16:05:00.000000+00:00",
        "event_clock_seq": 19
      },
      "version": 1
    },
    "hash": "9012345678901234567890abcdef1234567890abcdef1234567890abcdef",
    "tags": {}
  }
]
```

## Secondary Transactions

### Company-Led Tender Offer

```json
[
  {
    "event": {
      "event_id": "evt_tender_offer",
      "event_type": "TenderOffer",
      "payload": {
        "offer_price": 3.50,
        "security_class": "COMMON",
        "max_shares": 2000000,
        "offer_period_start": "2023-10-01",
        "offer_period_end": "2023-10-31",
        "proration_factor": 0.75,
        "eligibility_criteria": ["current_employees", "former_employees_90_days"]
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
    "hash": "012345678901234567890abcdef1234567890abcdef1234567890abcdef1",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_secondary_transfer_1",
      "event_type": "Transfer",
      "payload": {
        "from_holder": "employee_1",
        "to_holder": "secondary_buyer_1",
        "security_class": "COMMON",
        "shares_transferred": 50000,
        "transfer_price": 3.50,
        "transfer_type": "secondary",
        "transfer_date": "2023-10-15",
        "restrictions": []
      },
      "meta": {
        "source_doc_hash": "doc_secondary_sale_2023",
        "created_by": "counsel",
        "created_at": "2023-10-15T14:00:00+00:00",
        "event_clock_iso": "2023-10-15T14:00:00.000000+00:00",
        "event_clock_seq": 20
      },
      "version": 1
    },
    "hash": "12345678901234567890abcdef1234567890abcdef1234567890abcdef12",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_secondary_transfer_2",
      "event_type": "Transfer",
      "payload": {
        "from_holder": "employee_2",
        "to_holder": "secondary_buyer_2",
        "security_class": "COMMON",
        "shares_transferred": 75000,
        "transfer_price": 3.50,
        "transfer_type": "secondary",
        "transfer_date": "2023-10-20",
        "restrictions": []
      },
      "meta": {
        "source_doc_hash": "doc_secondary_sale_2023",
        "created_by": "counsel",
        "created_at": "2023-10-20T14:00:00+00:00",
        "event_clock_iso": "2023-10-20T14:00:00.000000+00:00",
        "event_clock_seq": 21
      },
      "version": 1
    },
    "hash": "2345678901234567890abcdef1234567890abcdef1234567890abcdef123",
    "tags": {}
  }
]
```

## Employee Equity Programs

### Comprehensive Employee Equity Setup

```json
[
  {
    "event": {
      "event_id": "evt_employee_iso",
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
  },
  {
    "event": {
      "event_id": "evt_employee_nso",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "employee_2",
        "holder_name": "John Doe",
        "group": "Direct shareholders",
        "security_class": "OPTION_NSO",
        "shares_issued": 75000,
        "strike_price": 0.227,
        "total_value": 17025,
        "vesting_schedule": {
          "type": "time_based",
          "cliff_months": 12,
          "vesting_months": 48,
          "vested_shares": 0,
          "acceleration_triggers": ["change_of_control", "termination_without_cause"]
        },
        "expiration_date": "2033-02-01",
        "early_exercise": false,
        "net_exercise": true
      },
      "meta": {
        "source_doc_hash": "doc_employee_grant_2023",
        "created_by": "company_admin",
        "created_at": "2023-02-01T10:00:00+00:00",
        "event_clock_iso": "2023-02-01T10:00:00.000000+00:00",
        "event_clock_seq": 6
      },
      "version": 1
    },
    "hash": "6789012345678901234567890abcdef1234567890abcdef1234567890abc",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_employee_rsa",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "employee_3",
        "holder_name": "Early Employee",
        "group": "Direct shareholders",
        "security_class": "RSA",
        "shares_issued": 50000,
        "price_per_share": 0.001,
        "total_value": 50,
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
  },
  {
    "event": {
      "event_id": "evt_employee_rsu",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "employee_4",
        "holder_name": "Senior Employee",
        "group": "Direct shareholders",
        "security_class": "RSU",
        "shares_issued": 25000,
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
  },
  {
    "event": {
      "event_id": "evt_executive_sar",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "executive_1",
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
]
```

## Change of Control

### Acquisition Event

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
        "liquidation_preference_payment": true,
        "escrow_amount": 10000000,
        "escrow_period_months": 18,
        "earnout_terms": {
          "enabled": true,
          "earnout_amount": 20000000,
          "earnout_period_years": 2,
          "earnout_metrics": ["revenue_target", "ebitda_target"]
        }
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

## Down Round with Pay-to-Play

### Down Round Scenario

```json
[
  {
    "event": {
      "event_id": "evt_down_round_close",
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
          {"key": "pay_to_play_enabled", "value": true},
          {"key": "convertibles_convert", "value": true}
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
  },
  {
    "event": {
      "event_id": "evt_down_round_investor",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "down_round_investor",
        "holder_name": "Rescue Capital",
        "group": "Investors",
        "security_class": "PREFERRED",
        "security_series": "B",
        "investment_amount": 2000000,
        "price_per_share": 0.50,
        "liquidation_preference": {
          "multiple": 1.0,
          "participating": false,
          "cap": null,
          "seniority": "senior"
        },
        "anti_dilution": {
          "type": "full_ratchet",
          "denominator_includes_pool": true,
          "denominator_includes_treasury": false,
          "adjustment_threshold": 0.0
        },
        "conversion_rights": {
          "automatic_conversion_triggers": ["qualified_ipo", "majority_vote"],
          "conversion_ratio": 1.0,
          "conversion_price": null,
          "forced_conversion_threshold": 0.5
        },
        "pro_rata_rights": {
          "enabled": true,
          "percentage": null,
          "super_pro_rata": false,
          "super_pro_rata_multiple": 1.5,
          "fixed_percentage_maintenance": false,
          "fixed_percentage": null
        }
      },
      "meta": {
        "source_doc_hash": "doc_down_round_2023",
        "created_by": "counsel",
        "created_at": "2023-09-01T11:05:00+00:00",
        "event_clock_iso": "2023-09-01T11:05:00.000000+00:00",
        "event_clock_seq": 19
      },
      "version": 1
    },
    "hash": "5678901234567890abcdef1234567890abcdef1234567890abcdef123456",
    "tags": {}
  },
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
        "event_clock_seq": 20
      },
      "version": 1
    },
    "hash": "6789012345678901234567890abcdef1234567890abcdef1234567890abc",
    "tags": {}
  }
]
```

## Multi-Round Growth Company

### Complete Growth Journey

```json
[
  // Founder Setup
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
  },
  {
    "event": {
      "event_id": "evt_initial_esop",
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
  },
  // Seed Round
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
  // Series A Round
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
          {"key": "convertibles_convert", "value": true}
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
  // Series B Round
  {
    "event": {
      "event_id": "evt_series_b_round_close",
      "event_type": "RoundClose",
      "payload": {
        "round_name": "Series B",
        "round_date": "2023-12-01",
        "pre_money_valuation": 40000000,
        "new_money": 10000000,
        "post_money_valuation": 50000000,
        "price_per_share": 2.00,
        "currency": "USD"
      },
      "meta": {
        "source_doc_hash": "doc_series_b_2023",
        "created_by": "finance_ops",
        "created_at": "2023-12-01T14:00:00+00:00",
        "event_clock_iso": "2023-12-01T14:00:00.000000+00:00",
        "event_clock_seq": 20
      },
      "version": 1
    },
    "hash": "5678901234567890abcdef1234567890abcdef1234567890abcdef123456",
    "tags": {}
  },
  {
    "event": {
      "event_id": "evt_series_b_investor",
      "event_type": "SecurityIssue",
      "payload": {
        "holder_id": "series_b_investor_1",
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
        "pro_rata_rights": {
          "enabled": true,
          "super_pro_rata": true,
          "super_pro_rata_multiple": 2.0
        }
      },
      "meta": {
        "source_doc_hash": "doc_series_b_2023",
        "created_by": "counsel",
        "created_at": "2023-12-01T14:05:00+00:00",
        "event_clock_iso": "2023-12-01T14:05:00.000000+00:00",
        "event_clock_seq": 21
      },
      "version": 1
    },
    "hash": "6789012345678901234567890abcdef1234567890abcdef1234567890abc",
    "tags": {}
  },
  // Acquisition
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

## Usage Instructions

### How to Use These Templates

1. **Copy the Template**: Select the scenario that best matches your situation
2. **Customize Fields**: Update holder names, amounts, dates, and other specific details
3. **Add Missing Events**: Include any additional events specific to your situation
4. **Validate**: Ensure all required fields are present and dates are chronological
5. **Test**: Run through the Cap Table Generator to verify calculations

### Customization Tips

- **Holder Names**: Use consistent naming conventions (e.g., "founder_1", "investor_1")
- **Event IDs**: Ensure unique identifiers for each event
- **Sequential Numbers**: Use sequential `event_clock_seq` values
- **Dates**: Use ISO date format (YYYY-MM-DD)
- **Amounts**: Use consistent currency and decimal precision

### Common Modifications

- **Add More Investors**: Duplicate investor events with different holder names
- **Include Employee Grants**: Add option/RSU grants for key employees
- **Add Convertibles**: Include SAFEs or notes before priced rounds
- **Secondary Transactions**: Add transfer events for liquidity events
- **Complex Terms**: Modify liquidation preferences, anti-dilution, or participation rights

These templates provide a solid foundation for modeling most cap table scenarios. For more complex situations, refer to the [Technical Schema](../docs/JSON_SCHEMA.md) for detailed field specifications and the [JSON Examples Guide](../docs/JSON_EXAMPLES.md) for additional examples.
