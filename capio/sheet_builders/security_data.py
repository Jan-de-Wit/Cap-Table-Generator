"""Security data sheet builder for central security information."""

from __future__ import annotations

from typing import Any, Dict, List

from .base import BaseSheetBuilder


class SecurityDataBuilder(BaseSheetBuilder):
    """Build Security Data sheet with central security information."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Security Data sheet."""
        worksheet = self.workbook.add_worksheet("Security Data")
        
        # Header
        self.write_header(worksheet, "Security Information - Central Data Source", bold=True)
        self.add_spacer(worksheet)
        
        # Create security information sections
        self._create_security_registry(worksheet, data, include_formulas)
        self._create_security_types(worksheet, data, include_formulas)
        self._create_security_classes(worksheet, data, include_formulas)
        self._create_security_terms(worksheet, data, include_formulas)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _create_security_registry(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create security registry section."""
        security_classes = data.get('security_classes', [])
        
        # If no OCF security classes, extract from events
        if not security_classes:
            security_classes = self._extract_security_classes_from_events(data)
        
        security_data = []
        for security in security_classes:
            security_data.append({
                "Security Class ID": security.get('security_class_id', ''),
                "Name": security.get('name', ''),
                "Security Type": security.get('security_type', ''),
                "Security Class": security.get('security_class', ''),
                "Series Name": security.get('series_name', 'N/A'),
                "Series Letter": security.get('series_letter', 'N/A'),
                "Seniority": security.get('seniority', 0),
                "Par Value": security.get('terms', {}).get('par_value', 0) if isinstance(security.get('terms'), dict) else 0,
                "Issue Price": security.get('terms', {}).get('issue_price', 0) if isinstance(security.get('terms'), dict) else 0,
                "Authorized Shares": security.get('terms', {}).get('authorized_shares', 0) if isinstance(security.get('terms'), dict) else 0,
                "Issued Shares": security.get('terms', {}).get('issued_shares', 0) if isinstance(security.get('terms'), dict) else 0,
                "Outstanding Shares": security.get('terms', {}).get('outstanding_shares', 0) if isinstance(security.get('terms'), dict) else 0,
                "Created At": security.get('created_at', 'N/A'),
                "Version": security.get('version', 1)
            })
        
        self.create_section(
            worksheet,
            "Security Registry",
            security_data,
            ["Security Class ID", "Name", "Security Type", "Security Class", "Series Name", "Series Letter",
             "Seniority", "Par Value", "Issue Price", "Authorized Shares", "Issued Shares", "Outstanding Shares",
             "Created At", "Version"],
            table_name="tbl_SecurityRegistry",
            column_formats={
                "Par Value": "currency",
                "Issue Price": "currency",
                "Authorized Shares": "shares",
                "Issued Shares": "shares",
                "Outstanding Shares": "shares"
            }
        )
    
    def _extract_security_classes_from_events(self, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract security classes from events DataFrame."""
        security_classes = []
        security_class_set = set()
        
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
                
                security_class = payload.get('security_class', '')
                if security_class and security_class not in security_class_set:
                    security_class_set.add(security_class)
                    
                    # Map to OCF security types
                    ocf_security_type = self._map_to_ocf_security_type(security_class)
                    
                    security_classes.append({
                        'security_class_id': f'security_{security_class.lower()}_{len(security_classes) + 1:03d}',
                        'name': self._get_security_display_name(security_class),
                        'security_type': ocf_security_type,
                        'security_class': self._get_security_class_category(ocf_security_type),
                        'created_at': event_row.get('meta', {}).get('created_at', '2023-01-01T00:00:00Z'),
                        'version': 1
                    })
        
        return security_classes
    
    def _create_security_types(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create security types reference section."""
        security_types_data = [
            # Common Stock Variants
            {"Type": "COMMON", "Description": "Common Stock", "Category": "EQUITY", "Voting": True, "Liquidation": "Residual"},
            {"Type": "COMMON_CLASS_B", "Description": "Class B Common Stock", "Category": "EQUITY", "Voting": True, "Liquidation": "Residual"},
            {"Type": "COMMON_NON_VOTING", "Description": "Non-Voting Common Stock", "Category": "EQUITY", "Voting": False, "Liquidation": "Residual"},
            {"Type": "COMMON_TRACKING", "Description": "Tracking Stock", "Category": "EQUITY", "Voting": True, "Liquidation": "Residual"},
            
            # Preferred Stock Variants
            {"Type": "PREFERRED", "Description": "Preferred Stock", "Category": "EQUITY", "Voting": True, "Liquidation": "Preferred"},
            {"Type": "PARTICIPATING_PREFERRED", "Description": "Participating Preferred Stock", "Category": "EQUITY", "Voting": True, "Liquidation": "Participating"},
            {"Type": "CAPPED_PARTICIPATING_PREFERRED", "Description": "Capped Participating Preferred Stock", "Category": "EQUITY", "Voting": True, "Liquidation": "Capped Participating"},
            {"Type": "NON_PARTICIPATING_PREFERRED", "Description": "Non-Participating Preferred Stock", "Category": "EQUITY", "Voting": True, "Liquidation": "Non-Participating"},
            {"Type": "REDEEMABLE_PREFERRED", "Description": "Redeemable Preferred Stock", "Category": "EQUITY", "Voting": True, "Liquidation": "Preferred"},
            {"Type": "CONVERTIBLE_PREFERRED", "Description": "Convertible Preferred Stock", "Category": "EQUITY", "Voting": True, "Liquidation": "Preferred"},
            
            # Convertible Instruments
            {"Type": "SAFE_PRE_MONEY", "Description": "Pre-Money SAFE", "Category": "EQUITY", "Voting": False, "Liquidation": "Convertible"},
            {"Type": "SAFE_POST_MONEY", "Description": "Post-Money SAFE", "Category": "EQUITY", "Voting": False, "Liquidation": "Convertible"},
            {"Type": "CONVERTIBLE_NOTE", "Description": "Convertible Note", "Category": "EQUITY", "Voting": False, "Liquidation": "Convertible"},
            {"Type": "CONVERTIBLE_EQUITY", "Description": "Convertible Equity", "Category": "EQUITY", "Voting": False, "Liquidation": "Convertible"},
            {"Type": "SAFT", "Description": "Simple Agreement for Future Tokens", "Category": "EQUITY", "Voting": False, "Liquidation": "Convertible"},
            
            # Options and Awards
            {"Type": "INCENTIVE_STOCK_OPTION", "Description": "Incentive Stock Option", "Category": "DERIVATIVE", "Voting": False, "Liquidation": "Exercise Required"},
            {"Type": "NON_QUALIFIED_STOCK_OPTION", "Description": "Non-Qualified Stock Option", "Category": "DERIVATIVE", "Voting": False, "Liquidation": "Exercise Required"},
            {"Type": "RESTRICTED_STOCK_AWARD", "Description": "Restricted Stock Award", "Category": "DERIVATIVE", "Voting": True, "Liquidation": "Vested"},
            {"Type": "RESTRICTED_STOCK_UNIT", "Description": "Restricted Stock Unit", "Category": "DERIVATIVE", "Voting": False, "Liquidation": "Settlement Required"},
            {"Type": "PERFORMANCE_STOCK_UNIT", "Description": "Performance Stock Unit", "Category": "DERIVATIVE", "Voting": False, "Liquidation": "Performance Based"},
            {"Type": "STOCK_APPRECIATION_RIGHT", "Description": "Stock Appreciation Right", "Category": "DERIVATIVE", "Voting": False, "Liquidation": "Cash Settlement"},
            {"Type": "PHANTOM_STOCK", "Description": "Phantom Stock", "Category": "DERIVATIVE", "Voting": False, "Liquidation": "Cash Settlement"},
            
            # Warrants and Debt
            {"Type": "WARRANT", "Description": "Warrant", "Category": "DERIVATIVE", "Voting": False, "Liquidation": "Exercise Required"},
            {"Type": "TOKEN_WARRANT", "Description": "Token Warrant", "Category": "DERIVATIVE", "Voting": False, "Liquidation": "Exercise Required"},
            {"Type": "SENIOR_DEBT", "Description": "Senior Debt", "Category": "DEBT", "Voting": False, "Liquidation": "Senior"},
            {"Type": "SUBORDINATED_DEBT", "Description": "Subordinated Debt", "Category": "DEBT", "Voting": False, "Liquidation": "Subordinated"},
            {"Type": "MEZZANINE_DEBT", "Description": "Mezzanine Debt", "Category": "DEBT", "Voting": False, "Liquidation": "Mezzanine"},
            
            # Specialized Instruments
            {"Type": "PROFITS_INTEREST_UNIT", "Description": "Profits Interest Unit", "Category": "EQUITY", "Voting": True, "Liquidation": "Profits Based"},
            {"Type": "TRACKING_STOCK", "Description": "Tracking Stock", "Category": "EQUITY", "Voting": True, "Liquidation": "Tracking Based"},
            {"Type": "REVENUE_SHARE", "Description": "Revenue Share", "Category": "EQUITY", "Voting": False, "Liquidation": "Revenue Based"},
            {"Type": "EMPLOYEE_STOCK_OPTION_POOL", "Description": "Employee Stock Option Pool", "Category": "POOL", "Voting": False, "Liquidation": "Pool"},
            
            # Token/Web3 Instruments
            {"Type": "UTILITY_TOKEN", "Description": "Utility Token", "Category": "TOKEN", "Voting": False, "Liquidation": "Utility"},
            {"Type": "SECURITY_TOKEN", "Description": "Security Token", "Category": "TOKEN", "Voting": True, "Liquidation": "Security"},
            {"Type": "GOVERNANCE_TOKEN", "Description": "Governance Token", "Category": "TOKEN", "Voting": True, "Liquidation": "Governance"}
        ]
        
        self.create_section(
            worksheet,
            "Security Types Reference",
            security_types_data,
            ["Type", "Description", "Category", "Voting", "Liquidation"],
            table_name="tbl_SecurityTypes"
        )
    
    def _create_security_classes(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create security classes reference section."""
        security_classes_data = [
            {"Class": "EQUITY", "Description": "Equity securities with ownership rights", "Voting Rights": "Yes", "Liquidation Priority": "Residual"},
            {"Class": "DEBT", "Description": "Debt instruments with fixed returns", "Voting Rights": "No", "Liquidation Priority": "Senior"},
            {"Class": "DERIVATIVE", "Description": "Derivative instruments with conditional rights", "Voting Rights": "Conditional", "Liquidation Priority": "Exercise Required"},
            {"Class": "TOKEN", "Description": "Digital tokens with utility or governance rights", "Voting Rights": "Conditional", "Liquidation Priority": "Token Based"},
            {"Class": "POOL", "Description": "Pooled instruments for employee compensation", "Voting Rights": "No", "Liquidation Priority": "Pool"}
        ]
        
        self.create_section(
            worksheet,
            "Security Classes Reference",
            security_classes_data,
            ["Class", "Description", "Voting Rights", "Liquidation Priority"],
            table_name="tbl_SecurityClasses"
        )
    
    def _create_security_terms(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create security terms reference section."""
        security_terms_data = [
            {"Term": "Liquidation Preference", "Description": "Priority in liquidation proceeds", "Default Value": "1.0x", "Type": "Multiple"},
            {"Term": "Anti-Dilution Protection", "Description": "Protection against dilution", "Default Value": "Broad-based WA", "Type": "Formula"},
            {"Term": "Conversion Rights", "Description": "Rights to convert to common stock", "Default Value": "1:1", "Type": "Ratio"},
            {"Term": "Voting Rights", "Description": "Voting power per share", "Default Value": "1 vote", "Type": "Count"},
            {"Term": "Pro Rata Rights", "Description": "Right to participate in future rounds", "Default Value": "Yes", "Type": "Boolean"},
            {"Term": "Redemption Rights", "Description": "Right to redeem shares", "Default Value": "No", "Type": "Boolean"},
            {"Term": "Transfer Restrictions", "Description": "Restrictions on share transfers", "Default Value": "ROFR", "Type": "Text"},
            {"Term": "Vesting Schedule", "Description": "Schedule for vesting of shares", "Default Value": "4yr/1yr cliff", "Type": "Schedule"},
            {"Term": "Dividend Rate", "Description": "Annual dividend rate", "Default Value": "0%", "Type": "Percentage"},
            {"Term": "Participation Cap", "Description": "Cap on participation in excess proceeds", "Default Value": "3x", "Type": "Multiple"}
        ]
        
        self.create_section(
            worksheet,
            "Security Terms Reference",
            security_terms_data,
            ["Term", "Description", "Default Value", "Type"],
            table_name="tbl_SecurityTerms"
        )
    
    def _map_to_ocf_security_type(self, security_class: str) -> str:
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
    
    def _get_security_display_name(self, security_class: str) -> str:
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
    
    def _get_security_class_category(self, ocf_security_type: str) -> str:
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
    
    def _apply_formatting(self, worksheet: Any) -> None:
        """Apply formatting to the worksheet."""
        # Freeze first row
        worksheet.freeze_panes(1, 0)
        
        # Set column widths
        worksheet.set_column(0, 0, 20)  # Security Class ID/Type/Class/Term
        worksheet.set_column(1, 1, 30)  # Name/Description
        worksheet.set_column(2, 2, 20)  # Security Type/Category/Default Value
        worksheet.set_column(3, 3, 15)  # Security Class/Voting/Type
        worksheet.set_column(4, 4, 15)  # Series Name/Liquidation
        worksheet.set_column(5, 5, 15)  # Series Letter
        worksheet.set_column(6, 6, 10)  # Seniority
        worksheet.set_column(7, 7, 12)  # Par Value
        worksheet.set_column(8, 8, 12)  # Issue Price
        worksheet.set_column(9, 9, 15)  # Authorized Shares
        worksheet.set_column(10, 10, 15)  # Issued Shares
        worksheet.set_column(11, 11, 15)  # Outstanding Shares
        worksheet.set_column(12, 12, 20)  # Created At
        worksheet.set_column(13, 13, 8)  # Version

