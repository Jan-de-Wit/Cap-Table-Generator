"""Stakeholder data sheet builder for central stakeholder information."""

from __future__ import annotations

from typing import Any, Dict, List

from .base import BaseSheetBuilder


class StakeholderDataBuilder(BaseSheetBuilder):
    """Build Stakeholder Data sheet with central stakeholder information."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Stakeholder Data sheet."""
        worksheet = self.workbook.add_worksheet("Stakeholder Data")
        
        # Header
        self.write_header(worksheet, "Stakeholder Information - Central Data Source", bold=True)
        self.add_spacer(worksheet)
        
        # Create stakeholder information sections
        self._create_stakeholder_registry(worksheet, data, include_formulas)
        self._create_stakeholder_types(worksheet, data, include_formulas)
        self._create_stakeholder_groups(worksheet, data, include_formulas)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _create_stakeholder_registry(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create stakeholder registry section."""
        stakeholders = data.get('stakeholders', [])
        
        # If no OCF stakeholders, extract from events
        if not stakeholders:
            stakeholders = self._extract_stakeholders_from_events(data)
        
        stakeholder_data = []
        for stakeholder in stakeholders:
            stakeholder_data.append({
                "Stakeholder ID": stakeholder.get('stakeholder_id', ''),
                "Name": stakeholder.get('name', ''),
                "Legal Name": stakeholder.get('legal_name', stakeholder.get('name', '')),
                "Stakeholder Type": stakeholder.get('stakeholder_type', 'UNKNOWN'),
                "Stakeholder Group": stakeholder.get('stakeholder_group', 'Other'),
                "Jurisdiction": stakeholder.get('jurisdiction', 'N/A'),
                "Tax ID": stakeholder.get('tax_id', 'N/A'),
                "Legal Structure": stakeholder.get('legal_structure', 'N/A'),
                "Email": stakeholder.get('contact_info', {}).get('email', 'N/A') if isinstance(stakeholder.get('contact_info'), dict) else 'N/A',
                "Phone": stakeholder.get('contact_info', {}).get('phone', 'N/A') if isinstance(stakeholder.get('contact_info'), dict) else 'N/A',
                "Is Issuer": stakeholder.get('is_issuer', False),
                "Is Affiliate": stakeholder.get('is_affiliate', False),
                "Created At": stakeholder.get('created_at', 'N/A'),
                "Version": stakeholder.get('version', 1)
            })
        
        self.create_section(
            worksheet,
            "Stakeholder Registry",
            stakeholder_data,
            ["Stakeholder ID", "Name", "Legal Name", "Stakeholder Type", "Stakeholder Group", 
             "Jurisdiction", "Tax ID", "Legal Structure", "Email", "Phone", 
             "Is Issuer", "Is Affiliate", "Created At", "Version"],
            table_name="tbl_StakeholderRegistry"
        )
    
    def _extract_stakeholders_from_events(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract stakeholders from events DataFrame."""
        stakeholders = []
        stakeholder_set = set()
        
        events_df = data.get('events_df')
        if events_df is not None and not events_df.empty:
            for _, event_row in events_df.iterrows():
                payload = event_row.get('payload', {})
                
                # Handle payload parsing
                if isinstance(payload, str):
                    import json
                    try:
                        payload = json.loads(payload)
                    except (json.JSONDecodeError, TypeError):
                        payload = {}
                elif not isinstance(payload, dict):
                    payload = {}
                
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
                    
                    stakeholders.append({
                        'stakeholder_id': f'stakeholder_{len(stakeholders) + 1:03d}',
                        'name': holder_name,
                        'stakeholder_type': stakeholder_type,
                        'stakeholder_group': group,
                        'created_at': event_row.get('meta', {}).get('created_at', '2023-01-01T00:00:00Z'),
                        'version': 1
                    })
        
        return stakeholders
    
    def _create_stakeholder_types(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create stakeholder types reference section."""
        stakeholder_types_data = [
            {"Type": "FOUNDER", "Description": "Company founder", "Category": "Management"},
            {"Type": "CO_FOUNDER", "Description": "Company co-founder", "Category": "Management"},
            {"Type": "CEO", "Description": "Chief Executive Officer", "Category": "Management"},
            {"Type": "EXECUTIVE", "Description": "Executive team member", "Category": "Management"},
            {"Type": "EMPLOYEE", "Description": "Current employee", "Category": "Employee"},
            {"Type": "CONTRACTOR", "Description": "Independent contractor", "Category": "Employee"},
            {"Type": "ADVISOR", "Description": "Company advisor", "Category": "Employee"},
            {"Type": "CONSULTANT", "Description": "Consultant", "Category": "Employee"},
            {"Type": "ANGEL_INVESTOR", "Description": "Angel investor", "Category": "Investor"},
            {"Type": "VENTURE_CAPITAL", "Description": "Venture capital fund", "Category": "Investor"},
            {"Type": "PRIVATE_EQUITY", "Description": "Private equity fund", "Category": "Investor"},
            {"Type": "STRATEGIC_INVESTOR", "Description": "Strategic investor", "Category": "Investor"},
            {"Type": "CORPORATE_VENTURE", "Description": "Corporate venture arm", "Category": "Investor"},
            {"Type": "SPV", "Description": "Special Purpose Vehicle", "Category": "Investment Vehicle"},
            {"Type": "SYNDICATE", "Description": "Investment syndicate", "Category": "Investment Vehicle"},
            {"Type": "CROWDFUNDING", "Description": "Crowdfunding platform", "Category": "Investment Vehicle"},
            {"Type": "FUND", "Description": "Investment fund", "Category": "Investment Vehicle"},
            {"Type": "TRUST", "Description": "Trust entity", "Category": "Other Entity"},
            {"Type": "ESTATE", "Description": "Estate", "Category": "Other Entity"},
            {"Type": "PARTNERSHIP", "Description": "Partnership", "Category": "Other Entity"},
            {"Type": "CORPORATION", "Description": "Corporation", "Category": "Other Entity"},
            {"Type": "LLC", "Description": "Limited Liability Company", "Category": "Other Entity"},
            {"Type": "EMPLOYEE_POOL", "Description": "Employee stock option pool", "Category": "Special"},
            {"Type": "TREASURY", "Description": "Treasury shares", "Category": "Special"},
            {"Type": "UNKNOWN", "Description": "Unknown stakeholder type", "Category": "Special"}
        ]
        
        self.create_section(
            worksheet,
            "Stakeholder Types Reference",
            stakeholder_types_data,
            ["Type", "Description", "Category"],
            table_name="tbl_StakeholderTypes"
        )
    
    def _create_stakeholder_groups(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create stakeholder groups reference section."""
        stakeholder_groups_data = [
            {"Group": "Founders & ESOP", "Description": "Company founders and employee stock option pool", "Priority": 1},
            {"Group": "Direct shareholders", "Description": "Direct equity holders", "Priority": 2},
            {"Group": "Investors", "Description": "External investors", "Priority": 3},
            {"Group": "Employees", "Description": "Current employees", "Priority": 4},
            {"Group": "Advisors", "Description": "Company advisors", "Priority": 5},
            {"Group": "Other", "Description": "Other stakeholders", "Priority": 6}
        ]
        
        self.create_section(
            worksheet,
            "Stakeholder Groups Reference",
            stakeholder_groups_data,
            ["Group", "Description", "Priority"],
            table_name="tbl_StakeholderGroups"
        )
    
    def _apply_formatting(self, worksheet: Any) -> None:
        """Apply formatting to the worksheet."""
        # Freeze first row
        worksheet.freeze_panes(1, 0)
        
        # Set column widths
        worksheet.set_column(0, 0, 15)  # Stakeholder ID/Type/Group
        worksheet.set_column(1, 1, 25)  # Name/Description
        worksheet.set_column(2, 2, 25)  # Legal Name/Category/Priority
        worksheet.set_column(3, 3, 20)  # Stakeholder Type
        worksheet.set_column(4, 4, 20)  # Stakeholder Group
        worksheet.set_column(5, 5, 15)  # Jurisdiction
        worksheet.set_column(6, 6, 15)  # Tax ID
        worksheet.set_column(7, 7, 15)  # Legal Structure
        worksheet.set_column(8, 8, 25)  # Email
        worksheet.set_column(9, 9, 15)  # Phone
        worksheet.set_column(10, 10, 10)  # Is Issuer
        worksheet.set_column(11, 11, 10)  # Is Affiliate
        worksheet.set_column(12, 12, 20)  # Created At
        worksheet.set_column(13, 13, 8)  # Version

