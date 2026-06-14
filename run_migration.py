import time
from config.database import get_db_engine
from src.repository import insert_data_to_db, create_database_indexes

def run_system_migration():
    print("==================================================")
    print("🚦 STARTING TRAFFIC SYSTEM DATA WAREHOUSE MIGRATION")
    print("==================================================")
    
    start_time = time.time()
    
    # 1. Initialize the DB Connection Pool
    engine = get_db_engine()
    
    # 2. Define path to data
    raw_data_path = "data/raw/Traffic_Violations.csv"
    
    try:
        # Run the full ETL pipeline (Extract, Transform, Load)
        insert_data_to_db(raw_data_path, engine)
        
        # Apply performance indexing structures
        create_database_indexes(engine)
        
        elapsed_time = time.time() - start_time
        print("==================================================")
        print(f"🎉 SUCCESS! Database is fully loaded and indexed.")
        print(f"⏱️ Total processing time: {elapsed_time:.2f} seconds")
        print("==================================================")
        
    except Exception as e:
        print(f"\n❌ CRITICAL MIGRATION FAILURE: {e}")

if __name__ == "__main__":
    run_system_migration()