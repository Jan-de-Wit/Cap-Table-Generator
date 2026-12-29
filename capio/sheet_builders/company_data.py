"""Company data sheet builder for central company information."""

from __future__ import annotations

from typing import Any, Dict, List

from .base import BaseSheetBuilder


class CompanyDataBuilder(BaseSheetBuilder):
    """Build Company Data sheet with central company information."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Company Data sheet."""
        worksheet = self.workbook.add_worksheet("Company Data")
        
        # Header
        self.write_header(worksheet, "Company Information - Central Data Source", bold=True)
        self.add_spacer(worksheet)
        
        # Create company information sections
        self._create_company_metadata(worksheet, data, include_formulas)
        self._create_policy_flags(worksheet, data, include_formulas)
        self._create_company_settings(worksheet, data, include_formulas)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _create_company_metadata(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create company metadata section."""
        company_data = data.get('company', {})
        
        metadata_data = [
            {"Field": "Company ID", "Value": company_data.get('company_id', 'N/A')},
            {"Field": "Company Name", "Value": company_data.get('name', 'N/A')},
            {"Field": "Legal Name", "Value": company_data.get('legal_name', 'N/A')},
            {"Field": "DBA Name", "Value": company_data.get('dba_name', 'N/A')},
            {"Field": "Jurisdiction", "Value": company_data.get('jurisdiction', 'N/A')},
            {"Field": "Incorporation Date", "Value": company_data.get('incorporation_date', 'N/A')},
            {"Field": "Legal Structure", "Value": company_data.get('legal_structure', 'N/A')},
            {"Field": "Tax ID", "Value": company_data.get('tax_id', 'N/A')},
            {"Field": "Base Currency", "Value": company_data.get('base_currency', 'USD')},
            {"Field": "Fiscal Year End", "Value": company_data.get('fiscal_year_end', 'N/A')},
            {"Field": "Authorized Shares", "Value": company_data.get('authorized_shares', 0)},
            {"Field": "Par Value per Share", "Value": company_data.get('par_value_per_share', 0)},
            {"Field": "Created At", "Value": company_data.get('created_at', 'N/A')},
            {"Field": "Version", "Value": company_data.get('version', 1)}
        ]
        
        self.create_section(
            worksheet,
            "Company Metadata",
            metadata_data,
            ["Field", "Value"],
            table_name="tbl_CompanyMetadata"
        )
    
    def _create_policy_flags(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create policy flags section."""
        policy_flags = data.get('policy_flags', [])
        
        if not policy_flags:
            # Add default policy flags
            policy_flags = [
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
                },
                {
                    'key': 'anti_dilution_type',
                    'value': 'broad_based_weighted_average',
                    'source': 'policy',
                    'description': 'Default anti-dilution protection type'
                }
            ]
        
        policy_data = []
        for flag in policy_flags:
            policy_data.append({
                "Key": flag.get('key', ''),
                "Value": flag.get('value', ''),
                "Source": flag.get('source', 'policy'),
                "Description": flag.get('description', ''),
                "Effective Date": flag.get('effective_date', 'N/A')
            })
        
        self.create_section(
            worksheet,
            "Policy Flags",
            policy_data,
            ["Key", "Value", "Source", "Description", "Effective Date"],
            table_name="tbl_PolicyFlags"
        )
    
    def _create_company_settings(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create company settings section."""
        settings_data = [
            {"Setting": "Default Currency", "Value": "USD", "Description": "Base currency for all calculations"},
            {"Setting": "Share Precision", "Value": 0, "Description": "Decimal places for share calculations"},
            {"Setting": "Currency Precision", "Value": 2, "Description": "Decimal places for currency calculations"},
            {"Setting": "Vesting Cliff Default", "Value": 12, "Description": "Default cliff period in months"},
            {"Setting": "Vesting Period Default", "Value": 48, "Description": "Default vesting period in months"},
            {"Setting": "Anti-Dilution Default", "Value": "broad_based_weighted_average", "Description": "Default anti-dilution type"},
            {"Setting": "Liquidation Preference Default", "Value": 1.0, "Description": "Default liquidation preference multiple"},
            {"Setting": "Pro Rata Rights Default", "Value": True, "Description": "Default pro rata rights enabled"}
        ]
        
        self.create_section(
            worksheet,
            "Company Settings",
            settings_data,
            ["Setting", "Value", "Description"],
            table_name="tbl_CompanySettings"
        )
    
    def _apply_formatting(self, worksheet: Any) -> None:
        """Apply formatting to the worksheet."""
        # Freeze first row
        worksheet.freeze_panes(1, 0)
        
        # Set column widths
        worksheet.set_column(0, 0, 25)  # Field/Key/Setting
        worksheet.set_column(1, 1, 20)  # Value
        worksheet.set_column(2, 2, 15)  # Source/Description
        worksheet.set_column(3, 3, 30)  # Description
        worksheet.set_column(4, 4, 15)  # Effective Date

