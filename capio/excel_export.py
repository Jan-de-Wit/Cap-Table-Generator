from __future__ import annotations

import json
from io import BytesIO
from typing import Literal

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
    AuditBuilder,
)


def build_workbook(
    *,
    events_df: pd.DataFrame,
    include_formulas: bool = True,
    engine: Literal["xlsxwriter", "openpyxl", "auto"] = "xlsxwriter",
) -> bytes:
    """Build comprehensive cap table workbook with formula-driven calculations."""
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
        
        # Combine all data for comprehensive processing
        all_data = {
            **equity_data,
            **conversion_data,
            **exercise_data,
            **transfer_data,
            **corporate_action_data,
            **special_event_data,
            'events_df': events_df,  # Pass original events DataFrame
        }
        
        # Build sheets in optimal order (data → calc → presentation)
        MetadataBuilder(wb, xw).create(all_data, include_formulas)
        ParametersBuilder(wb, xw).create(equity_data, include_formulas)
        TransactionsBuilder(wb, xw).create(all_data, include_formulas)
        HoldingsBuilder(wb, xw).create(all_data, include_formulas)
        ConvertiblesBuilder(wb, xw).create(all_data, include_formulas)
        CapTableBuilder(wb, xw).create(all_data, include_formulas)
        WaterfallBuilder(wb, xw).create(equity_data, include_formulas)
        AuditBuilder(wb, xw).create(all_data, include_formulas)
    
    return buf.getvalue()