from sqlalchemy import Column, String, Integer, DateTime, Date, Text, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import UUID
from app.database.database import Base
import uuid
from datetime import datetime, timezone

class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String)
    is_active = Column(Boolean, default=True)
    token_balance = Column(Integer, default=0, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    employment_history = relationship("EmploymentHistory", back_populates="user")
    skills = relationship("Skill", back_populates="user")
    certifications = relationship("Certification", back_populates="user")
    character_strengths = relationship("CharacterStrength", back_populates="user")
    values = relationship("Value", back_populates="user")
    culture_preferences = relationship("CulturePreference", back_populates="user")
    career_goals = relationship("CareerGoal", back_populates="user")
    job_descriptions = relationship("JobDescription", back_populates="user")
    transactions = relationship("Transaction", back_populates="user")

class EmploymentHistory(Base):
    __tablename__ = "employment_history"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    job_title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date)  # Nullable for current positions
    responsibilities = Column(Text)
    achievements = Column(Text)
    employment_type = Column(String)  # full-time, part-time, contract, etc.
    salary_range = Column(String)  # Nullable for future use
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="employment_history")

class Skill(Base):
    __tablename__ = "skills"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    skill_name = Column(String, nullable=False)
    proficiency_level = Column(String)  # beginner, intermediate, advanced, expert
    years_experience = Column(Integer)
    last_used_date = Column(Date)
    description = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="skills")

class Certification(Base):
    __tablename__ = "certifications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    certification_name = Column(String, nullable=False)
    issuing_organization = Column(String, nullable=False)
    issue_date = Column(Date, nullable=False)
    expiry_date = Column(Date)
    credential_id = Column(String)
    verification_url = Column(String)
    description = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="certifications")

class CharacterStrength(Base):
    __tablename__ = "character_strengths"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    strength_name = Column(String, nullable=False)
    description = Column(Text)
    self_rating = Column(Integer)  # 1-5 rating
    examples = Column(Text)  # Examples of how this strength has been demonstrated
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="character_strengths")

class Value(Base):
    __tablename__ = "values"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    value_name = Column(String, nullable=False)
    importance_rating = Column(Integer, nullable=False)  # 1-5 rating
    description = Column(Text)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="values")

class CulturePreference(Base):
    __tablename__ = "culture_preferences"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    preference_type = Column(String, nullable=False)  # collaborative, hierarchical, innovative, etc.
    description = Column(Text)
    importance_level = Column(String)  # must-have, preferred, nice-to-have
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="culture_preferences")

class CareerGoal(Base):
    __tablename__ = "career_goals"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    goal_type = Column(String, nullable=False)  # short-term, long-term
    title = Column(String, nullable=False)
    description = Column(Text)
    timeline = Column(String)  # 1-2 years, 3-5 years, etc.
    category = Column(String)  # role advancement, skill development, industry change
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="career_goals")


class PaymentMethod(Base):
    __tablename__ = "payment"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    payment_type = Column(String, nullable=False)
    encrypted_details = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    transaction_type = Column(String, nullable=False)  # 'credit', 'debit'
    tokens = Column(Integer, nullable=False)
    balance_after = Column(Integer, nullable=False)
    generation_type = Column(String)  # 'evaluation', 'cv', 'cover_letter'
    generation_id = Column(UUID(as_uuid=True))
    successful = Column(Boolean, default=True)
    reason = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="transactions")

class JobDescription(Base):
    __tablename__ = "job_descriptions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    description = Column(Text)
    company_url = Column(String)
    job_url = Column(String)  # URL from which job description was imported
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    user = relationship("User", back_populates="job_descriptions")
    company_info = relationship("CompanyInformation", back_populates="job_description", uselist=False)
    evaluations = relationship("GeneratedEvaluation", back_populates="job_description")
    cvs = relationship("GeneratedCV", back_populates="job_description")
    cover_letters = relationship("GeneratedCoverLetter", back_populates="job_description")

class CompanyInformation(Base):
    __tablename__ = "company_information"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    job_description_id = Column(UUID(as_uuid=True), ForeignKey("job_descriptions.id"), nullable=False)
    company_name = Column(String, nullable=False)
    company_url = Column(String)
    description = Column(Text)
    values = Column(Text)
    culture = Column(Text)
    size = Column(String)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    job_description = relationship("JobDescription", back_populates="company_info")

class GeneratedEvaluation(Base):
    __tablename__ = "generated_evaluations"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    job_description_id = Column(UUID(as_uuid=True), ForeignKey("job_descriptions.id"), nullable=False)
    transaction_id = Column(UUID(as_uuid=True), ForeignKey("transactions.id"), nullable=False)
    input_prompt = Column(Text)
    output_content = Column(Text, nullable=False)
    version = Column(Integer, default=1)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    job_description = relationship("JobDescription", back_populates="evaluations")

class GeneratedCV(Base):
    __tablename__ = "generated_cv"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    job_description_id = Column(UUID(as_uuid=True), ForeignKey("job_descriptions.id"), nullable=False)
    transaction_id = Column(UUID(as_uuid=True), ForeignKey("transactions.id"), nullable=False)
    input_prompt = Column(Text)
    output_content = Column(Text, nullable=False)
    career_level = Column(String(50), nullable=False)
    length_pages = Column(Integer, nullable=False, default=1)
    version = Column(Integer, default=1)
    has_been_edited = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    job_description = relationship("JobDescription", back_populates="cvs")

class GeneratedCoverLetter(Base):
    __tablename__ = "generated_cover_letters"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    job_description_id = Column(UUID(as_uuid=True), ForeignKey("job_descriptions.id"), nullable=False)
    transaction_id = Column(UUID(as_uuid=True), ForeignKey("transactions.id"), nullable=False)
    input_prompt = Column(Text)
    output_content = Column(Text, nullable=False)
    length_words = Column(Integer)
    style = Column(String(50))
    version = Column(Integer, default=1)
    has_been_edited = Column(Boolean, default=False, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    job_description = relationship("JobDescription", back_populates="cover_letters")