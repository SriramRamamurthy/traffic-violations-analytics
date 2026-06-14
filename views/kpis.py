import streamlit as st
import pandas as pd
from sqlalchemy import text

def render_kpi_metrics(engine, filters):
    """
    Queries and displays top-level global summary stats metric cards.
    """
    # 1. Handle empty filter arrays gracefully to prevent SQL syntax errors
    if not filters["violations"] or not filters["genders"] or not filters["races"]:
        st.warning("Please select at least one filtering criteria option.")
        return

    # 2. Dynamically build structural string placeholders matching element lengths (?, ?, ?)
    v_placeholders = ", ".join([":" + f"v{i}" for i in range(len(filters["violations"]))])
    g_placeholders = ", ".join([":" + f"g{i}" for i in range(len(filters["genders"]))])
    r_placeholders = ", ".join([":" + f"r{i}" for i in range(len(filters["races"]))])

    query = f"""
        SELECT COUNT(*) as total_stops,
               SUM(CASE WHEN Accident = 1 THEN 1 ELSE 0 END) as total_accidents,
               SUM(CASE WHEN Alcohol = 1 THEN 1 ELSE 0 END) as total_dui
        FROM traffic_violations
        WHERE Violation_Group IN ({v_placeholders})
          AND Gender IN ({g_placeholders})
          AND Race IN ({r_placeholders})
    """
    
    if filters["severe_only"]:
        query += " AND Is_Severe_Incident = 1"

    # 3. Construct a flattened, explicit key-value dictionary mapping parameter pairs
    param_dict = {}
    for i, val in enumerate(filters["violations"]): param_dict[f"v{i}"] = val
    for i, val in enumerate(filters["genders"]): param_dict[f"g{i}"] = val
    for i, val in enumerate(filters["races"]): param_dict[f"r{i}"] = val

    # 4. Execute safe database call extraction
    with engine.connect() as conn:
        result = conn.execute(text(query), param_dict).mappings().fetchone()

    total_stops = result["total_stops"] or 0
    total_accidents = result["total_accidents"] or 0
    total_dui = result["total_dui"] or 0
    
    accident_rate = (total_accidents / total_stops * 100) if total_stops > 0 else 0

    st.subheader("📊 Key Performance Metrics")
    col1, col2, col3 = st.columns(3)
    
    col1.metric("Total Violations Logged", f"{total_stops:,}")
    col2.metric("Accident Involvement", f"{total_accidents:,}", f"{accident_rate:.2f}% Rate", delta_color="inverse")
    col3.metric("Impaired Driving Incidents", f"{total_dui:,}")