from __future__ import annotations
# isort: skip_file

from pathlib import Path

import pandas as pd
import streamlit as st

from capio.api import get_events
from capio.api import get_snapshot
from capio.excel_export import build_workbook
from core.auth import Principal
from core.auth import Role
from core.config import PolicyConfig
from typing import Literal


st.set_page_config(page_title="Cap Table Engine", layout="wide")

st.sidebar.header("Options")
include_formulas = st.sidebar.checkbox("Include Excel formulas (for auditing)", value=True)
engine = st.sidebar.selectbox("Excel engine", ("xlsxwriter", "openpyxl"), index=0)
store_file = st.sidebar.text_input("Event store file", value="sample_events.json")

st.title("Cap Table Engine — Audit Workbook")

if st.button("Generate Excel"):
    store_path = Path(store_file)
    principal = Principal(user_id="demo_user", role=Role.COMPANY_ADMIN)
    events = get_events(store_path, principal)
    snap = get_snapshot(store_path, PolicyConfig(), principal)

    events_df = pd.DataFrame([
        {
            "event_id": e.event.event_id,
            "event_type": getattr(e.event.event_type, "value", e.event.event_type),
            "payload": e.event.payload,  # Include payload as dict
            "created_at": e.event.meta.created_at,
            "created_by": e.event.meta.created_by,
        }
        for e in events
    ])
    snap_df = pd.DataFrame([
        {
            "version": snap.version,
            "as_of_events": snap.as_of_events,
            "repro_hash": snap.reproducibility_hash,
        }
    ])

    engine_lit: Literal["xlsxwriter", "openpyxl", "auto"] = (
        "xlsxwriter" if engine == "xlsxwriter" else "openpyxl"
    )
    xlsx_bytes = build_workbook(
        events_df=events_df,
        snapshot_df=snap_df,
        include_formulas=include_formulas,
        engine=engine_lit,
    )

    st.download_button(
        "Download workbook",
        data=xlsx_bytes,
        file_name="cap_table_audit.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

