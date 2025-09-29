-- Applyza Database Schema (PostgreSQL)
-- This file contains the complete database schema for reference

-- Enable UUID extension for PostgreSQL
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table - stores user account information
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR UNIQUE NOT NULL,
    hashed_password VARCHAR NOT NULL,
    full_name VARCHAR,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Employment History table - stores user work history
CREATE TABLE employment_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    job_title VARCHAR NOT NULL,
    company VARCHAR NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE, -- Nullable for current positions
    responsibilities TEXT,
    achievements TEXT,
    employment_type VARCHAR, -- full-time, part-time, contract, etc.
    salary_range VARCHAR, -- Nullable for future use
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Skills table - stores user technical and professional skills
CREATE TABLE skills (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    skill_name VARCHAR NOT NULL,
    proficiency_level VARCHAR, -- beginner, intermediate, advanced, expert
    years_experience INTEGER,
    last_used_date DATE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Certifications table - stores user certifications and credentials
CREATE TABLE certifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    certification_name VARCHAR NOT NULL,
    issuing_organization VARCHAR NOT NULL,
    issue_date DATE NOT NULL,
    expiry_date DATE,
    credential_id VARCHAR,
    verification_url VARCHAR,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Character Strengths table - stores user character strengths and personal attributes
CREATE TABLE character_strengths (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    strength_name VARCHAR NOT NULL,
    description TEXT,
    self_rating INTEGER, -- 1-5 rating
    examples TEXT, -- Examples of how this strength has been demonstrated
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Values table - stores user work values and priorities
CREATE TABLE values (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    value_name VARCHAR NOT NULL,
    importance_rating INTEGER NOT NULL, -- 1-5 rating
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Culture Preferences table - stores user workplace culture preferences
CREATE TABLE culture_preferences (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    preference_type VARCHAR NOT NULL, -- collaborative, hierarchical, innovative, etc.
    description TEXT NOT NULL,
    importance_level VARCHAR, -- must-have, preferred, nice-to-have
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Career Goals table - stores user short-term and long-term career goals
CREATE TABLE career_goals (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    goal_type VARCHAR NOT NULL, -- short-term, long-term
    title VARCHAR NOT NULL,
    description TEXT NOT NULL,
    timeline VARCHAR, -- 1-2 years, 3-5 years, etc.
    category VARCHAR, -- role advancement, skill development, industry change
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Payment methods table - stores payment information
CREATE TABLE payment (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    payment_type VARCHAR NOT NULL,
    encrypted_details TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Transactions table - tracks token credits and debits
CREATE TABLE transactions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    transaction_type VARCHAR NOT NULL, -- 'credit', 'debit'
    tokens INTEGER NOT NULL,
    balance_after INTEGER NOT NULL,
    generation_type VARCHAR, -- 'evaluation', 'cv', 'cover_letter'
    generation_id UUID,
    successful BOOLEAN DEFAULT TRUE,
    reason VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Job descriptions table - stores uploaded job postings
CREATE TABLE job_descriptions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    title VARCHAR NOT NULL,
    company VARCHAR NOT NULL,
    description TEXT NOT NULL,
    company_url VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id)
);

-- Company information table - stores scraped company data
CREATE TABLE company_information (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    job_description_id UUID NOT NULL,
    company_name VARCHAR NOT NULL,
    company_url VARCHAR,
    description TEXT,
    values TEXT,
    culture TEXT,
    size VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_description_id) REFERENCES job_descriptions (id)
);

-- Generated evaluations table - stores AI-generated job fit assessments
CREATE TABLE generated_evaluations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    job_description_id UUID NOT NULL,
    transaction_id UUID NOT NULL,
    input_prompt TEXT,
    output_content TEXT NOT NULL,
    version INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (job_description_id) REFERENCES job_descriptions (id),
    FOREIGN KEY (transaction_id) REFERENCES transactions (id)
);

-- Generated CV table - stores AI-generated tailored CVs
CREATE TABLE generated_cv (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    job_description_id UUID NOT NULL,
    transaction_id UUID NOT NULL,
    input_prompt TEXT,
    output_content TEXT NOT NULL,
    version INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (job_description_id) REFERENCES job_descriptions (id),
    FOREIGN KEY (transaction_id) REFERENCES transactions (id)
);

-- Generated cover letters table - stores AI-generated cover letters
CREATE TABLE generated_cover_letters (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL,
    job_description_id UUID NOT NULL,
    transaction_id UUID NOT NULL,
    input_prompt TEXT,
    output_content TEXT NOT NULL,
    length_words INTEGER,
    style VARCHAR,
    version INTEGER DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (job_description_id) REFERENCES job_descriptions (id),
    FOREIGN KEY (transaction_id) REFERENCES transactions (id)
);

-- Create indexes for better performance
CREATE INDEX idx_users_email ON users (email);
CREATE INDEX idx_employment_history_user_id ON employment_history (user_id);
CREATE INDEX idx_skills_user_id ON skills (user_id);
CREATE INDEX idx_certifications_user_id ON certifications (user_id);
CREATE INDEX idx_character_strengths_user_id ON character_strengths (user_id);
CREATE INDEX idx_values_user_id ON values (user_id);
CREATE INDEX idx_culture_preferences_user_id ON culture_preferences (user_id);
CREATE INDEX idx_career_goals_user_id ON career_goals (user_id);
CREATE INDEX idx_transactions_user_id ON transactions (user_id);
CREATE INDEX idx_job_descriptions_user_id ON job_descriptions (user_id);
CREATE INDEX idx_generated_evaluations_user_id ON generated_evaluations (user_id);
CREATE INDEX idx_generated_cv_user_id ON generated_cv (user_id);
CREATE INDEX idx_generated_cover_letters_user_id ON generated_cover_letters (user_id);