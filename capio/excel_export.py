from __future__ import annotations

import json
from io import BytesIO
from typing import Literal, Dict, Any, List

import pandas as pd

from capio.event_extractors import (
    EquityExtractor,
    ConversionExtractor,
    ExerciseExtractor,
    TransferExtractor,
    CorporateActionExtractor,
    SpecialEventExtractor,
)
from capio.sheet_builders import (
    MetadataBuilder,
    ParametersBuilder,
    TransactionsBuilder,
    HoldingsBuilder,
    ConvertiblesBuilder,
    CapTableBuilder,
    WaterfallBuilder,
    CompanyDataBuilder,
    StakeholderDataBuilder,
    SecurityDataBuilder,
    ValidationBuilder,
)


def build_workbook(
    *,
    events_df: pd.DataFrame,
    include_formulas: bool = True,
    engine: Literal["xlsxwriter", "openpyxl", "auto"] = "xlsxwriter",
    ocf_enhanced: bool = True,
) -> bytes:
    """Build comprehensive OCF-enhanced cap table workbook with central data sources."""
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine=engine) as xw:
        wb = xw.book
        
        # Extract data from all event types
        equity_data = EquityExtractor(events_df).extract()
        conversion_data = ConversionExtractor(events_df).extract()
        exercise_data = ExerciseExtractor(events_df).extract()
        transfer_data = TransferExtractor(events_df).extract()
        corporate_action_data = CorporateActionExtractor(events_df).extract()
        special_event_data = SpecialEventExtractor(events_df).extract()
        
        # Extract OCF-enhanced data if available
        ocf_data = _extract_ocf_data(events_df) if ocf_enhanced else {}
        
        # Combine all data for comprehensive processing
        all_data = {
            **equity_data,
            **conversion_data,
            **exercise_data,
            **transfer_data,
            **corporate_action_data,
            **special_event_data,
            **ocf_data,
            'events_df': events_df,  # Pass original events DataFrame
            'ocf_enhanced': ocf_enhanced,
        }
        
        if ocf_enhanced:
            # Build OCF-enhanced sheets in optimal order (central data → calc → presentation)
            MetadataBuilder(wb, xw).create(all_data, include_formulas)
            
            # Central data source sheets (source of truth)
            CompanyDataBuilder(wb, xw).create(all_data, include_formulas)
            StakeholderDataBuilder(wb, xw).create(all_data, include_formulas)
            SecurityDataBuilder(wb, xw).create(all_data, include_formulas)
            
            # Calculation and analysis sheets
            ParametersBuilder(wb, xw).create(all_data, include_formulas)
            TransactionsBuilder(wb, xw).create(all_data, include_formulas)
            HoldingsBuilder(wb, xw).create(all_data, include_formulas)
            ConvertiblesBuilder(wb, xw).create(all_data, include_formulas)
            CapTableBuilder(wb, xw).create(all_data, include_formulas)
            WaterfallBuilder(wb, xw).create(all_data, include_formulas)
            
            # Validation and audit
            ValidationBuilder(wb, xw).create(all_data, include_formulas)
        else:
            # Legacy sheet order for backward compatibility
            MetadataBuilder(wb, xw).create(all_data, include_formulas)
            ParametersBuilder(wb, xw).create(equity_data, include_formulas)
            TransactionsBuilder(wb, xw).create(all_data, include_formulas)
            HoldingsBuilder(wb, xw).create(all_data, include_formulas)
            ConvertiblesBuilder(wb, xw).create(all_data, include_formulas)
            CapTableBuilder(wb, xw).create(all_data, include_formulas)
            WaterfallBuilder(wb, xw).create(equity_data, include_formulas)
    
    return buf.getvalue()


def _parse_meta_field(meta_field: Any, key: str, default: str) -> str:
    """Parse meta field which might be a string or dict."""
    if isinstance(meta_field, str):
        try:
            meta_dict = json.loads(meta_field)
            return meta_dict.get(key, default)
        except (json.JSONDecodeError, TypeError):
            return default
    elif isinstance(meta_field, dict):
        return meta_field.get(key, default)
    else:
        return default

def _extract_ocf_data(events_df: pd.DataFrame) -> Dict[str, Any]:
    """Extract OCF-enhanced data from events DataFrame."""
    ocf_data = {
        'company': {},
        'stakeholders': [],
        'security_classes': [],
        'policy_flags': [],
        'validation_summary': {},
        'interoperability': {}
    }
    
    # Extract company information from first event or metadata
    if not events_df.empty:
        first_event = events_df.iloc[0]
        payload = first_event.get('payload', {})
        meta = first_event.get('meta', {})
        
        # Handle payload parsing
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except (json.JSONDecodeError, TypeError):
                payload = {}
        elif not isinstance(payload, dict):
            payload = {}
        
        # Handle meta parsing
        if isinstance(meta, str):
            try:
                meta = json.loads(meta)
            except (json.JSONDecodeError, TypeError):
                meta = {}
        elif not isinstance(meta, dict):
            meta = {}
        
        # Extract basic company info
        ocf_data['company'] = {
            'company_id': 'comp_default_001',
            'name': payload.get('company_name', 'Default Company'),
            'legal_name': payload.get('legal_name', payload.get('company_name', 'Default Company')),
            'base_currency': payload.get('currency', 'USD'),
            'jurisdiction': payload.get('jurisdiction', 'Delaware'),
            'created_at': meta.get('created_at', '2023-01-01T00:00:00Z'),
            'version': 1
        }
    
    # Extract stakeholders from all events
    stakeholder_set = set()
    for _, event_row in events_df.iterrows():
        payload = event_row.get('payload', {})
        meta = event_row.get('meta', {})
        
        # Handle payload parsing
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except (json.JSONDecodeError, TypeError):
                payload = {}
        elif not isinstance(payload, dict):
            payload = {}
        
        # Handle meta parsing
        if isinstance(meta, str):
            try:
                meta = json.loads(meta)
            except (json.JSONDecodeError, TypeError):
                meta = {}
        elif not isinstance(meta, dict):
            meta = {}
        
        holder_name = payload.get('holder_name') or payload.get('holder_id', '')
        if holder_name and holder_name not in stakeholder_set:
            stakeholder_set.add(holder_name)
            
            # Determine stakeholder type based on group and security class
            group = payload.get('group', 'Other')
            security_class = payload.get('security_class', '')
            
            if group == 'Founders & ESOP':
                stakeholder_type = 'FOUNDER' if 'founder' in holder_name.lower() else 'EMPLOYEE'
            elif group == 'Investors':
                stakeholder_type = 'VENTURE_CAPITAL'
            elif group == 'Employees':
                stakeholder_type = 'EMPLOYEE'
            else:
                stakeholder_type = 'UNKNOWN'
            
            ocf_data['stakeholders'].append({
                'stakeholder_id': f'stakeholder_{len(ocf_data["stakeholders"]) + 1:03d}',
                'name': holder_name,
                'stakeholder_type': stakeholder_type,
                'stakeholder_group': group,
                'created_at': meta.get('created_at', '2023-01-01T00:00:00Z'),
                'version': 1
            })
    
    # Extract security classes from all events
    security_class_set = set()
    for _, event_row in events_df.iterrows():
        payload = event_row.get('payload', {})
        
        # Handle payload parsing
        if isinstance(payload, str):
            try:
                payload = json.loads(payload)
            except (json.JSONDecodeError, TypeError):
                payload = {}
        elif not isinstance(payload, dict):
            payload = {}
        
        security_class = payload.get('security_class', '')
        if security_class and security_class not in security_class_set:
            security_class_set.add(security_class)
            
            # Map to OCF security types
            ocf_security_type = _map_to_ocf_security_type(security_class)
            
            ocf_data['security_classes'].append({
                'security_class_id': f'security_{security_class.lower()}_{len(ocf_data["security_classes"]) + 1:03d}',
                'name': _get_security_display_name(security_class),
                'security_type': ocf_security_type,
                'security_class': _get_security_class_category(ocf_security_type),
                'created_at': _parse_meta_field(event_row.get('meta', {}), 'created_at', '2023-01-01T00:00:00Z'),
                'version': 1
            })
    
    # Add default policy flags
    ocf_data['policy_flags'] = [
        {
            'key': 'fd.includeUnallocatedPool',
            'value': True,
            'source': 'policy',
            'description': 'Include unallocated option pool in fully diluted calculations'
        },
        {
            'key': 'rsu.countAt',
            'value': 'settlement',
            'source': 'policy',
            'description': 'Count RSUs at settlement rather than grant'
        }
    ]
    
    # Add validation summary
    ocf_data['validation_summary'] = {
        'total_entities': len(ocf_data['stakeholders']) + len(ocf_data['security_classes']) + 1,
        'valid_entities': len(ocf_data['stakeholders']) + len(ocf_data['security_classes']) + 1,
        'total_errors': 0,
        'total_warnings': 0,
        'validation_version': '1.0'
    }
    
    # Add interoperability info
    ocf_data['interoperability'] = {
        'ocf_version': '1.0',
        'schema_version': '2.0',
        'export_format': 'ocf_compliant',
        'validation_level': 'standard'
    }
    
    return ocf_data


def _map_to_ocf_security_type(security_class: str) -> str:
    """Map legacy security class to OCF security type."""
    mapping = {
        'COMMON': 'COMMON',
        'PREFERRED': 'PREFERRED',
        'OPTION_ISO': 'INCENTIVE_STOCK_OPTION',
        'OPTION_NSO': 'NON_QUALIFIED_STOCK_OPTION',
        'RSA': 'RESTRICTED_STOCK_AWARD',
        'RSU': 'RESTRICTED_STOCK_UNIT',
        'SAFE_PRE': 'SAFE_PRE_MONEY',
        'SAFE_POST': 'SAFE_POST_MONEY',
        'NOTE': 'CONVERTIBLE_NOTE',
        'WARRANT': 'WARRANT',
        'ESOP': 'EMPLOYEE_STOCK_OPTION_POOL',
    }
    return mapping.get(security_class, security_class)


def _get_security_display_name(security_class: str) -> str:
    """Get display name for security class."""
    display_names = {
        'COMMON': 'Common Stock',
        'PREFERRED': 'Preferred Stock',
        'OPTION_ISO': 'Incentive Stock Options',
        'OPTION_NSO': 'Non-Qualified Stock Options',
        'RSA': 'Restricted Stock Awards',
        'RSU': 'Restricted Stock Units',
        'SAFE_PRE': 'Pre-Money SAFE',
        'SAFE_POST': 'Post-Money SAFE',
        'NOTE': 'Convertible Note',
        'WARRANT': 'Warrant',
        'ESOP': 'Employee Stock Option Pool',
    }
    return display_names.get(security_class, security_class)


def _get_security_class_category(ocf_security_type: str) -> str:
    """Get security class category for OCF security type."""
    if ocf_security_type in ['COMMON', 'PREFERRED']:
        return 'EQUITY'
    elif ocf_security_type in ['INCENTIVE_STOCK_OPTION', 'NON_QUALIFIED_STOCK_OPTION', 'RESTRICTED_STOCK_AWARD', 'RESTRICTED_STOCK_UNIT']:
        return 'DERIVATIVE'
    elif ocf_security_type in ['SAFE_PRE_MONEY', 'SAFE_POST_MONEY', 'CONVERTIBLE_NOTE']:
        return 'EQUITY'  # Convertible instruments
    elif ocf_security_type == 'WARRANT':
        return 'DERIVATIVE'
    elif ocf_security_type == 'EMPLOYEE_STOCK_OPTION_POOL':
        return 'POOL'
    else:
        return 'EQUITY'