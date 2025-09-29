import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'api'))

from sqlalchemy import create_engine
from app.database.database import Base
from app.models.models import *
from app.core.config import settings

def create_tables():
    """Create all database tables"""
    engine = create_engine(settings.database_url)
    
    try:
        print("Dropping existing tables...")
        Base.metadata.drop_all(bind=engine)
        
        print("Creating new database tables...")
        Base.metadata.create_all(bind=engine)
        print("Database tables created successfully")
    except Exception as e:
        print(f"Database operation failed: {e}")
        raise
    
    # Print information about created tables
    print("\nCreated tables:")
    for table_name in Base.metadata.tables.keys():
        print(f"  - {table_name}")
    
    print(f"\nTotal tables created: {len(Base.metadata.tables)}")

if __name__ == "__main__":
    create_tables()