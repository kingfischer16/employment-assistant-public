import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'api'))

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.models.models import (
    User, Transaction, EmploymentHistory, Skill, Certification, CharacterStrength,
    Value, CulturePreference, CareerGoal
)
from app.services.auth_service import get_password_hash
from app.core.config import settings
from datetime import date
import uuid

def create_sample_user():
    """Create a sample user with initial tokens for testing"""
    engine = create_engine(settings.database_url)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    db = SessionLocal()
    
    try:
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == "test@applyza.ai").first()
        if existing_user:
            print("Sample user already exists")
            return
        
        # Create sample user
        sample_user = User(
            email="test@applyza.ai",
            hashed_password=get_password_hash("XaR012c5#M"),
            full_name="Test User"
        )
        db.add(sample_user)
        db.commit()
        db.refresh(sample_user)
        
        # Give user initial tokens
        initial_transaction = Transaction(
            user_id=sample_user.id,
            transaction_type="credit",
            tokens=25,
            balance_after=25,
            successful=True
        )
        db.add(initial_transaction)
        db.commit()
        
        print(f"Sample user created: {sample_user.email}")
        print(f"Initial tokens: 25")
        
        # Create sample employment history
        employment_records = [
            EmploymentHistory(
                user_id=sample_user.id,
                job_title="Senior Software Engineer",
                company="TechCorp Inc.",
                start_date=date(2022, 1, 15),
                end_date=date(2024, 6, 30),
                responsibilities="Led development of microservices architecture, managed team of 5 developers",
                achievements="Improved system performance by 40%, delivered 3 major features on time",
                employment_type="full-time"
            ),
            EmploymentHistory(
                user_id=sample_user.id,
                job_title="Data Scientist",
                company="AI Innovations",
                start_date=date(2024, 8, 1),
                end_date=None,  # Current position
                responsibilities="Machine learning model development, data analysis and visualization",
                achievements="Built predictive model with 95% accuracy, reduced processing time by 60%",
                employment_type="full-time"
            )
        ]
        
        # Create sample skills
        skills = [
            Skill(user_id=sample_user.id, skill_name="Python", proficiency_level="expert", years_experience=5),
            Skill(user_id=sample_user.id, skill_name="React.js", proficiency_level="advanced", years_experience=3),
            Skill(user_id=sample_user.id, skill_name="Machine Learning", proficiency_level="advanced", years_experience=2),
            Skill(user_id=sample_user.id, skill_name="PostgreSQL", proficiency_level="intermediate", years_experience=4)
        ]
        
        # Create sample certifications
        certifications = [
            Certification(
                user_id=sample_user.id,
                certification_name="AWS Solutions Architect",
                issuing_organization="Amazon Web Services",
                issue_date=date(2023, 3, 15),
                expiry_date=date(2026, 3, 15)
            )
        ]
        
        # Create sample character strengths
        strengths = [
            CharacterStrength(
                user_id=sample_user.id,
                strength_name="Problem Solving",
                description="Strong analytical thinking and creative solution development",
                self_rating=5
            ),
            CharacterStrength(
                user_id=sample_user.id,
                strength_name="Team Leadership",
                description="Experience leading cross-functional teams",
                self_rating=4
            )
        ]
        
        # Create sample values
        values = [
            Value(user_id=sample_user.id, value_name="Work-Life Balance", importance_rating=5),
            Value(user_id=sample_user.id, value_name="Learning & Growth", importance_rating=5),
            Value(user_id=sample_user.id, value_name="Autonomy", importance_rating=4),
            Value(user_id=sample_user.id, value_name="Recognition", importance_rating=3)
        ]
        
        # Create sample culture preferences
        culture_prefs = [
            CulturePreference(
                user_id=sample_user.id,
                preference_type="collaborative",
                description="Prefer collaborative work environment with open communication",
                importance_level="must-have"
            ),
            CulturePreference(
                user_id=sample_user.id,
                preference_type="innovative",
                description="Value companies that embrace new technologies and creative solutions",
                importance_level="preferred"
            )
        ]
        
        # Create sample career goals
        career_goals = [
            CareerGoal(
                user_id=sample_user.id,
                goal_type="short-term",
                title="Senior Team Lead Position",
                description="Advance to a senior team lead role with increased management responsibilities",
                timeline="1-2 years",
                category="role advancement"
            ),
            CareerGoal(
                user_id=sample_user.id,
                goal_type="long-term",
                title="Technology Director",
                description="Move into executive leadership role overseeing technology strategy",
                timeline="3-5 years",
                category="role advancement"
            )
        ]
        
        
        # Add all sample data
        for records in [employment_records, skills, certifications, strengths, values, culture_prefs, career_goals]:
            for record in records:
                db.add(record)
        
        db.commit()
        print("Sample data created successfully!")
        
    except Exception as e:
        print(f"Error creating sample user: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_sample_user()