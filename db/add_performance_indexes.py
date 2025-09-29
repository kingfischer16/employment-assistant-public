"""
Database performance indexes migration
Adds essential indexes to improve query performance for common operations
"""

import logging
from sqlalchemy import text, create_engine, MetaData, Table
from sqlalchemy.exc import SQLAlchemyError
import os
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def get_database_url():
    """Get database URL from environment variables"""
    return os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/employment_assistant")

def create_indexes():
    """Create performance indexes for database optimization"""
    
    # Critical indexes based on common query patterns:
    indexes = [
        # Transactions table - most critical for atomic operations
        "CREATE INDEX IF NOT EXISTS idx_transactions_user_created_desc ON transactions(user_id, created_at DESC);",
        "CREATE INDEX IF NOT EXISTS idx_transactions_generation ON transactions(generation_type, generation_id);",
        
        # Job descriptions - frequently queried by user
        "CREATE INDEX IF NOT EXISTS idx_job_descriptions_user_created_desc ON job_descriptions(user_id, created_at DESC);",
        
        # Generated evaluations - queried by job and user, sorted by version/date
        "CREATE INDEX IF NOT EXISTS idx_generated_evaluations_job_user ON generated_evaluations(job_description_id, user_id);",
        "CREATE INDEX IF NOT EXISTS idx_generated_evaluations_created_desc ON generated_evaluations(created_at DESC);",
        
        # User profile related tables - queried together via joins
        "CREATE INDEX IF NOT EXISTS idx_employment_history_user_start_date ON employment_history(user_id, start_date DESC);",
        "CREATE INDEX IF NOT EXISTS idx_skills_user ON skills(user_id);",
        "CREATE INDEX IF NOT EXISTS idx_certifications_user_issue_date ON certifications(user_id, issue_date DESC);",
        "CREATE INDEX IF NOT EXISTS idx_character_strengths_user ON character_strengths(user_id);",
        "CREATE INDEX IF NOT EXISTS idx_values_user ON values(user_id);",
        "CREATE INDEX IF NOT EXISTS idx_culture_preferences_user ON culture_preferences(user_id);",
        "CREATE INDEX IF NOT EXISTS idx_career_goals_user ON career_goals(user_id);",
        
        # Company information - linked to job descriptions
        "CREATE INDEX IF NOT EXISTS idx_company_information_job ON company_information(job_description_id);",
    ]
    
    try:
        engine = create_engine(get_database_url())
        
        logger.info("Starting database index creation...")
        
        with engine.connect() as conn:
            for index_sql in indexes:
                try:
                    logger.info(f"Creating index: {index_sql[:50]}...")
                    conn.execute(text(index_sql))
                    logger.info("✓ Index created successfully")
                except SQLAlchemyError as e:
                    if "already exists" in str(e).lower():
                        logger.info("✓ Index already exists, skipping")
                    else:
                        logger.error(f"✗ Failed to create index: {e}")
                        raise
            conn.commit()
        
        logger.info("All indexes processed successfully!")
        
    except Exception as e:
        logger.error(f"Migration failed: {e}")
        raise

def drop_indexes():
    """Drop the created indexes (rollback function)"""
    
    # Drop statements for rollback
    drop_statements = [
        "DROP INDEX IF EXISTS idx_transactions_user_created_desc;",
        "DROP INDEX IF EXISTS idx_transactions_generation;",
        "DROP INDEX IF EXISTS idx_job_descriptions_user_created_desc;",
        "DROP INDEX IF EXISTS idx_generated_evaluations_job_user;",
        "DROP INDEX IF EXISTS idx_generated_evaluations_created_desc;",
        "DROP INDEX IF EXISTS idx_employment_history_user_start_date;",
        "DROP INDEX IF EXISTS idx_skills_user;",
        "DROP INDEX IF EXISTS idx_certifications_user_issue_date;",
        "DROP INDEX IF EXISTS idx_character_strengths_user;",
        "DROP INDEX IF EXISTS idx_values_user;",
        "DROP INDEX IF EXISTS idx_culture_preferences_user;",
        "DROP INDEX IF EXISTS idx_career_goals_user;",
        "DROP INDEX IF EXISTS idx_company_information_job;",
    ]
    
    try:
        engine = create_engine(get_database_url())
        
        logger.info("Starting index removal...")
        
        with engine.connect() as conn:
            for drop_sql in drop_statements:
                try:
                    logger.info(f"Dropping index: {drop_sql[:40]}...")
                    conn.execute(text(drop_sql))
                    logger.info("✓ Index dropped successfully")
                except SQLAlchemyError as e:
                    if "does not exist" in str(e).lower():
                        logger.info("✓ Index doesn't exist, skipping")
                    else:
                        logger.error(f"✗ Failed to drop index: {e}")
            conn.commit()
        
        logger.info("Index removal completed!")
        
    except Exception as e:
        logger.error(f"Rollback failed: {e}")
        raise

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "--rollback":
        logger.info("Running rollback...")
        drop_indexes()
    else:
        logger.info("Running migration...")
        create_indexes()