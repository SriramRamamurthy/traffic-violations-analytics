import streamlit as st
import pandas as pd
from sqlalchemy import text

def render_sidebar_filters(engine):
    """
    Renders interactive multi-select filters in the sidebar panel.
    Returns a dictionary containing user filter selections.
    """
    st.sidebar.header("🔍 Dashboard Filters")
    
    # Run rapid individual queries to get unique values for our filters
    with engine.connect() as conn:
        genders = [r[0] for r in conn.execute(text("SELECT DISTINCT Gender FROM traffic_violations WHERE Gender IS NOT NULL")).fetchall()]
        violation_groups = [r[0] for r in conn.execute(text("SELECT DISTINCT Violation_Group FROM traffic_violations WHERE Violation_Group IS NOT NULL")).fetchall()]
        races = [r[0] for r in conn.execute(text("SELECT DISTINCT Race FROM traffic_violations WHERE Race IS NOT NULL")).fetchall()]
    
    # 1. Render Multiselect UI Widgets
    selected_violations = st.sidebar.multiselect(
        "Violation Category", options=violation_groups, default=violation_groups
    )
    
    selected_genders = st.sidebar.multiselect(
        "Driver Gender", options=genders, default=genders
    )
    
    selected_races = st.sidebar.multiselect(
        "Driver Race", options=races, default=races
    )
    
    # 2. Render Severe Incident Toggle Filter
    show_severe_only = st.sidebar.checkbox("Show Severe Incidents Only", value=False)
    
    # Consolidate user parameters into a single configuration dictionary
    return {
        "violations": selected_violations,
        "genders": selected_genders,
        "races": selected_races,
        "severe_only": show_severe_only
    }