import streamlit as st
from config.database import get_db_engine

# Import our custom view components from Phase 5
from views.filters import render_sidebar_filters
from views.kpis import render_kpi_metrics
from views.charts import render_dashboard_visuals

# 1. Initialize Streamlit Page Layout Settings Configuration
st.set_page_config(
    page_title="Traffic Violations Insight System",
    page_icon="🚦",
    layout="wide",
    initial_sidebar_state="expanded"
)

def main():
    # --- HEADER SECTION ---
    st.title("🚦 Traffic Violations Insight System")
    st.markdown(
        "Transforming raw, high-volume urban safety datasets into "
        "actionable road safety and enforcement insights. Developed via Python, SQLite & Streamlit."
    )
    
    # 2. Establish Database Connection Pool Engine Safely
    try:
        engine = get_db_engine()
    except Exception as e:
        st.error(f"❌ Failed to connect to the analytical database storage layer: {e}")
        return

    # 3. Render the User Sidebar Panel Filters Component
    # This automatically returns a dictionary containing chosen filter values
    filters = render_sidebar_filters(engine)
    
    # Check to prevent processing crashes if the user unchecks all options
    if not filters["violations"] or not filters["genders"] or not filters["races"]:
        st.warning("⚠️ Please select at least one parameter category filter options in the sidebar.")
        return

    st.write("---")
    
    # 4. Render Top Row Key Summary Performance Indicator Metrics Cards
    render_kpi_metrics(engine, filters)
    
    st.write("---")
    
    # 5. Render Exploratory Visual Charts and Hotspot Geospatial Maps
    render_dashboard_visuals(engine, filters)

if __name__ == "__main__":
    main()