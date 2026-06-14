import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import text

def render_dashboard_visuals(engine, filters):
    """
    Pulls data and displays analytical charts and spatial location heatmaps.
    """
    if not filters["violations"] or not filters["genders"] or not filters["races"]:
        return

    st.subheader("📈 Exploratory Data Analytics Insights")
    
    # 1. Dynamically build structural string placeholders matching element lengths (?, ?, ?)
    v_placeholders = ", ".join([":" + f"v{i}" for i in range(len(filters["violations"]))])
    g_placeholders = ", ".join([":" + f"g{i}" for i in range(len(filters["genders"]))])
    r_placeholders = ", ".join([":" + f"r{i}" for i in range(len(filters["races"]))])

    # 2. Map structural values explicitly into a flattened parameters dictionary object
    param_dict = {}
    for i, val in enumerate(filters["violations"]): param_dict[f"v{i}"] = val
    for i, val in enumerate(filters["genders"]): param_dict[f"g{i}"] = val
    for i, val in enumerate(filters["races"]): param_dict[f"r{i}"] = val

    # --- CHART 1: TIME OF DAY DISTRIBUTION ---
    time_query = f"""
        SELECT Time_Of_Day_Bucket, COUNT(*) as volume 
        FROM traffic_violations
        WHERE Violation_Group IN ({v_placeholders}) 
          AND Gender IN ({g_placeholders}) 
          AND Race IN ({r_placeholders})
    """
    if filters["severe_only"]:
        time_query += " AND Is_Severe_Incident = 1"
    time_query += " GROUP BY Time_Of_Day_Bucket"

    with engine.connect() as conn:
        time_df = pd.read_sql_query(text(time_query), conn, params=param_dict)

    chart_col, map_col = st.columns([1.2, 1])
    
    with chart_col:
        st.markdown("**Violation Volumes across Time Buckets**")
        if not time_df.empty:
            fig = px.bar(
                time_df, x='Time_Of_Day_Bucket', y='volume',
                labels={'Time_Of_Day_Bucket': 'Time Window', 'volume': 'Incident Count'},
                template="seaborn", color_discrete_sequence=['#1E3A8A']
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No timeline records found matching current selections.")

    # --- CHART 2: HOTSPOT MAP LOCATIONS ---
    with map_col:
        st.markdown("**Incident Location Hotspots**")
        map_query = f"""
            SELECT Latitude as latitude, Longitude as longitude 
            FROM traffic_violations
            WHERE Violation_Group IN ({v_placeholders}) 
            AND Gender IN ({g_placeholders}) 
            AND Race IN ({r_placeholders})
            AND Latitude IS NOT NULL AND Longitude IS NOT NULL
        """
        if filters["severe_only"]:
            map_query += " AND Is_Severe_Incident = 1"
        map_query += " LIMIT 3000"

        with engine.connect() as conn:
            map_data = pd.read_sql_query(text(map_query), conn, params=param_dict)

        if not map_data.empty:
            st.map(map_data, zoom=10)
        else:
            st.info("No coordinate coordinates found to map matching current criteria.")