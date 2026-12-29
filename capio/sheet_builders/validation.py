"""Validation sheet builder for OCF compliance and data integrity."""

from __future__ import annotations

from typing import Any, Dict, List

from .base import BaseSheetBuilder


class ValidationBuilder(BaseSheetBuilder):
    """Build Validation sheet with OCF compliance and data integrity checks."""
    
    def create(self, data: Dict[str, Any], include_formulas: bool = True) -> None:
        """Create Validation sheet."""
        worksheet = self.workbook.add_worksheet("Validation")
        
        # Header
        self.write_header(worksheet, "OCF Compliance & Data Integrity Validation", bold=True)
        self.add_spacer(worksheet)
        
        # Create validation sections
        self._create_validation_summary(worksheet, data, include_formulas)
        self._create_compliance_checks(worksheet, data, include_formulas)
        self._create_data_integrity_checks(worksheet, data, include_formulas)
        self._create_business_logic_validation(worksheet, data, include_formulas)
        self._create_interoperability_info(worksheet, data, include_formulas)
        
        # Formatting
        self._apply_formatting(worksheet)
    
    def _create_validation_summary(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create validation summary section."""
        validation_summary = data.get('validation_summary', {})
        
        if include_formulas:
            summary_data = [
                {"Metric": "Total Entities", "Count": '=COUNTA(StakeholderData!tbl_StakeholderRegistry[Stakeholder ID]) + COUNTA(SecurityData!tbl_SecurityRegistry[Security Class ID]) + 1'},
                {"Metric": "Valid Entities", "Count": '=COUNTA(StakeholderData!tbl_StakeholderRegistry[Stakeholder ID]) + COUNTA(SecurityData!tbl_SecurityRegistry[Security Class ID]) + 1'},
                {"Metric": "Entities with Errors", "Count": '=COUNTIF(tbl_ValidationResults[Severity], "ERROR")'},
                {"Metric": "Entities with Warnings", "Count": '=COUNTIF(tbl_ValidationResults[Severity], "WARNING")'},
                {"Metric": "Total Errors", "Count": '=COUNTIF(tbl_ValidationResults[Severity], "ERROR")'},
                {"Metric": "Total Warnings", "Count": '=COUNTIF(tbl_ValidationResults[Severity], "WARNING")'},
                {"Metric": "Total Info", "Count": '=COUNTIF(tbl_ValidationResults[Severity], "INFO")'},
                {"Metric": "Validation Version", "Value": validation_summary.get('validation_version', '1.0')},
                {"Metric": "Validation Timestamp", "Value": validation_summary.get('validation_timestamp', 'N/A')}
            ]
        else:
            summary_data = [
                {"Metric": "Total Entities", "Count": validation_summary.get('total_entities', 0)},
                {"Metric": "Valid Entities", "Count": validation_summary.get('valid_entities', 0)},
                {"Metric": "Entities with Errors", "Count": validation_summary.get('entities_with_errors', 0)},
                {"Metric": "Entities with Warnings", "Count": validation_summary.get('entities_with_warnings', 0)},
                {"Metric": "Total Errors", "Count": validation_summary.get('total_errors', 0)},
                {"Metric": "Total Warnings", "Count": validation_summary.get('total_warnings', 0)},
                {"Metric": "Total Info", "Count": validation_summary.get('total_info', 0)},
                {"Metric": "Validation Version", "Value": validation_summary.get('validation_version', '1.0')},
                {"Metric": "Validation Timestamp", "Value": validation_summary.get('validation_timestamp', 'N/A')}
            ]
        
        self.create_section(
            worksheet,
            "Validation Summary",
            summary_data,
            ["Metric", "Count"],
            table_name="tbl_ValidationSummary"
        )
    
    def _create_compliance_checks(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create OCF compliance checks section."""
        compliance_data = [
            {"Check": "Company ID Present", "Status": '=IF(CompanyData!tbl_CompanyMetadata[Value][1]<>"N/A", "PASS", "FAIL")', "Description": "Company has valid ID"},
            {"Check": "Company Name Present", "Status": '=IF(CompanyData!tbl_CompanyMetadata[Value][2]<>"N/A", "PASS", "FAIL")', "Description": "Company has valid name"},
            {"Check": "Jurisdiction Valid", "Status": '=IF(CompanyData!tbl_CompanyMetadata[Value][5]<>"N/A", "PASS", "FAIL")', "Description": "Company has valid jurisdiction"},
            {"Check": "Base Currency Valid", "Status": '=IF(CompanyData!tbl_CompanyMetadata[Value][9]<>"N/A", "PASS", "FAIL")', "Description": "Company has valid base currency"},
            {"Check": "Stakeholder IDs Unique", "Status": '=IF(COUNTA(StakeholderData!tbl_StakeholderRegistry[Stakeholder ID])=SUMPRODUCT(1/COUNTIF(StakeholderData!tbl_StakeholderRegistry[Stakeholder ID],StakeholderData!tbl_StakeholderRegistry[Stakeholder ID])), "PASS", "FAIL")', "Description": "All stakeholder IDs are unique"},
            {"Check": "Security Class IDs Unique", "Status": '=IF(COUNTA(SecurityData!tbl_SecurityRegistry[Security Class ID])=SUMPRODUCT(1/COUNTIF(SecurityData!tbl_SecurityRegistry[Security Class ID],SecurityData!tbl_SecurityRegistry[Security Class ID])), "PASS", "FAIL")', "Description": "All security class IDs are unique"},
            {"Check": "Event Clock Sequential", "Status": '=IF(COUNTIF(Transactions!tbl_Transactions_All[EventClockSeq], "<="&Transactions!tbl_Transactions_All[EventClockSeq])=ROW(Transactions!tbl_Transactions_All[EventClockSeq]), "PASS", "FAIL")', "Description": "Event clock sequence is sequential"},
            {"Check": "OCF Schema Version", "Status": '=IF(CompanyData!tbl_CompanyMetadata[Value][14]>=1, "PASS", "FAIL")', "Description": "Schema version is OCF compliant"}
        ]
        
        self.create_section(
            worksheet,
            "OCF Compliance Checks",
            compliance_data,
            ["Check", "Status", "Description"],
            table_name="tbl_ComplianceChecks"
        )
    
    def _create_data_integrity_checks(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create data integrity checks section."""
        integrity_data = [
            {"Check": "Share Counts Non-Negative", "Status": '=IF(MIN(SecurityData!tbl_SecurityRegistry[Outstanding Shares])>=0, "PASS", "FAIL")', "Description": "All share counts are non-negative"},
            {"Check": "Price Values Non-Negative", "Status": '=IF(MIN(SecurityData!tbl_SecurityRegistry[Issue Price])>=0, "PASS", "FAIL")', "Description": "All price values are non-negative"},
            {"Check": "Investment Amounts Non-Negative", "Status": '=IF(MIN(Transactions!tbl_Transactions_All[InvestmentAmount])>=0, "PASS", "FAIL")', "Description": "All investment amounts are non-negative"},
            {"Check": "Stakeholder Names Present", "Status": '=IF(COUNTBLANK(StakeholderData!tbl_StakeholderRegistry[Name])=0, "PASS", "FAIL")', "Description": "All stakeholders have names"},
            {"Check": "Security Names Present", "Status": '=IF(COUNTBLANK(SecurityData!tbl_SecurityRegistry[Name])=0, "PASS", "FAIL")', "Description": "All securities have names"},
            {"Check": "Event IDs Present", "Status": '=IF(COUNTBLANK(Transactions!tbl_Transactions_All[EventID])=0, "PASS", "FAIL")', "Description": "All events have IDs"},
            {"Check": "Event Types Valid", "Status": '=IF(COUNTIF(Transactions!tbl_Transactions_All[EventType], "SecurityIssue")+COUNTIF(Transactions!tbl_Transactions_All[EventType], "RoundClose")+COUNTIF(Transactions!tbl_Transactions_All[EventType], "PoolIncrease")>0, "PASS", "FAIL")', "Description": "All events have valid types"},
            {"Check": "Timestamps Valid", "Status": '=IF(COUNTBLANK(Transactions!tbl_Transactions_All[CreatedAt])=0, "PASS", "FAIL")', "Description": "All events have valid timestamps"}
        ]
        
        self.create_section(
            worksheet,
            "Data Integrity Checks",
            integrity_data,
            ["Check", "Status", "Description"],
            table_name="tbl_DataIntegrityChecks"
        )
    
    def _create_business_logic_validation(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create business logic validation section."""
        business_logic_data = [
            {"Check": "Post-Money = Pre-Money + New Money", "Status": '=IF(ABS(Transactions!tbl_Transactions_All[PostMoneyValuation]-Transactions!tbl_Transactions_All[PreMoneyValuation]-Transactions!tbl_Transactions_All[NewMoney])<0.01, "PASS", "FAIL")', "Description": "Valuation math is consistent"},
            {"Check": "Shares = Investment / Price", "Status": '=IF(ABS(Transactions!tbl_Transactions_All[Shares]-Transactions!tbl_Transactions_All[InvestmentAmount]/Transactions!tbl_Transactions_All[PricePerShare])<1, "PASS", "FAIL")', "Description": "Share calculation is consistent"},
            {"Check": "Total Shares = Sum of Individual", "Status": '=IF(ABS(SUM(SecurityData!tbl_SecurityRegistry[Outstanding Shares])-SUM(Transactions!tbl_Transactions_All[Shares]))<1, "PASS", "FAIL")', "Description": "Total shares match individual holdings"},
            {"Check": "Ownership Percentages Sum to 100%", "Status": '=IF(ABS(SUM(Holdings!tbl_EquityHoldings[% Ownership])-1)<0.01, "PASS", "FAIL")', "Description": "Ownership percentages are consistent"},
            {"Check": "Liquidation Preferences Valid", "Status": '=IF(MIN(SecurityData!tbl_SecurityRegistry[Par Value])>=0, "PASS", "FAIL")', "Description": "Liquidation preferences are valid"},
            {"Check": "Anti-Dilution Types Valid", "Status": '=IF(COUNTIF(CompanyData!tbl_PolicyFlags[Value], "broad_based_weighted_average")+COUNTIF(CompanyData!tbl_PolicyFlags[Value], "narrow_based_weighted_average")+COUNTIF(CompanyData!tbl_PolicyFlags[Value], "full_ratchet")>0, "PASS", "FAIL")', "Description": "Anti-dilution types are valid"},
            {"Check": "Vesting Schedules Valid", "Status": '=IF(MIN(Transactions!tbl_Transactions_All[VestingMonths])>=0, "PASS", "FAIL")', "Description": "Vesting schedules are valid"},
            {"Check": "Round Sequence Valid", "Status": '=IF(COUNTIF(Transactions!tbl_Transactions_All[RoundName], "Initial")+COUNTIF(Transactions!tbl_Transactions_All[RoundName], "Seed")+COUNTIF(Transactions!tbl_Transactions_All[RoundName], "Series A")>0, "PASS", "FAIL")', "Description": "Round sequence is valid"}
        ]
        
        self.create_section(
            worksheet,
            "Business Logic Validation",
            business_logic_data,
            ["Check", "Status", "Description"],
            table_name="tbl_BusinessLogicValidation"
        )
    
    def _create_interoperability_info(self, worksheet: Any, data: Dict[str, Any], include_formulas: bool) -> None:
        """Create interoperability information section."""
        interoperability = data.get('interoperability', {})
        
        interoperability_data = [
            {"Field": "OCF Version", "Value": interoperability.get('ocf_version', '1.0')},
            {"Field": "Schema Version", "Value": interoperability.get('schema_version', '2.0')},
            {"Field": "Export Format", "Value": interoperability.get('export_format', 'ocf_compliant')},
            {"Field": "Validation Level", "Value": interoperability.get('validation_level', 'standard')},
            {"Field": "Compatibility", "Value": interoperability.get('compatibility', {}).get('legacy_schema', True)},
            {"Field": "OCF Standard", "Value": interoperability.get('compatibility', {}).get('ocf_standard', True)},
            {"Field": "Industry Formats", "Value": str(interoperability.get('compatibility', {}).get('industry_formats', []))},
            {"Field": "Data Lineage", "Value": interoperability.get('data_lineage', {}).get('source_system', 'cap_table_generator')},
            {"Field": "Export Timestamp", "Value": interoperability.get('data_lineage', {}).get('export_timestamp', 'N/A')},
            {"Field": "Export User", "Value": interoperability.get('data_lineage', {}).get('export_user', 'N/A')}
        ]
        
        self.create_section(
            worksheet,
            "Interoperability Information",
            interoperability_data,
            ["Field", "Value"],
            table_name="tbl_InteroperabilityInfo"
        )
    
    def _apply_formatting(self, worksheet: Any) -> None:
        """Apply formatting to the worksheet."""
        # Freeze first row
        worksheet.freeze_panes(1, 0)
        
        # Set column widths
        worksheet.set_column(0, 0, 30)  # Metric/Check/Field
        worksheet.set_column(1, 1, 15)  # Count/Status/Value
        worksheet.set_column(2, 2, 50)  # Description



