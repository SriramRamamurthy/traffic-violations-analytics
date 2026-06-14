import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine
from src.cleaning import run_cleaning_pipeline
from src.features import build_engineered_features

def insert_data_to_db(file_path: str, engine: Engine):
    """
    Reads the full raw dataset, passes it through cleaning & feature engineering,
    and streams the output directly into the SQLite database.
    """
    print("⏳ Step 1/3: Reading raw dataset into memory (approx. 10 lakh rows)...")
    # Read the full file safely using low_memory=False to prevent mixed-type inference drops
    raw_df = pd.read_csv(file_path, low_memory=False)
    
    print("⏳ Step 2/3: Launching Phase 2 Cleaning & Phase 3 Feature Engineering...")
    cleaned_df = run_cleaning_pipeline(raw_df)
    final_df = build_engineered_features(cleaned_df)
    
    print("⏳ Step 3/3: Streaming optimized records to SQLite database table...")
    # This automatically builds the table schema and loads the data rows
    final_df.to_sql(
        name='traffic_violations', 
        con=engine, 
        if_exists='replace', 
        index=False
    )
    print("✅ Full dataset written successfully to the database!")

def create_database_indexes(engine: Engine):
    """
    Executes raw SQL commands to build strategic indexes on columns 
    frequently utilized as multi-select filter widgets in the UI.
    """
    print("⏳ Generating optimization indexes for dashboard filter columns...")
    
    # SQLite commands to optimize query search paths
    index_commands = [
        'CREATE INDEX IF NOT EXISTS idx_date ON traffic_violations("Date Of Stop");',
        'CREATE INDEX IF NOT EXISTS idx_violation_group ON traffic_violations("Violation_Group");',
        'CREATE INDEX IF NOT EXISTS idx_gender ON traffic_violations("Gender");',
        'CREATE INDEX IF NOT EXISTS idx_race ON traffic_violations("Race");',
        'CREATE INDEX IF NOT EXISTS idx_severe ON traffic_violations("Is_Severe_Incident");'
    ]
    
    # Establish a direct execution context channel to run raw SQL
    with engine.begin() as connection:
        for command in index_commands:
            connection.execute(text(command))
            
    print("✅ Optimization indexes applied successfully!")