import os
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

# This dynamically figures out where your database file should live on your computer
DB_PATH = os.path.join(os.path.dirname(__file__), '../traffic_violations.db')
DATABASE_URL = f"sqlite:///{DB_PATH}"

def get_db_engine():
    """
    Creates and returns a SQLAlchemy database engine connection.
    Includes basic error handling to catch connection bugs early.
    """
    try:
        # The engine acts as the core portal between Python and your SQL database
        engine = create_engine(DATABASE_URL, echo=False)
        return engine
    except SQLAlchemyError as e:
        print(f"❌ Database connection initialization failed: {e}")
        raise e