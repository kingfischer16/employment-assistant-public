from typing import Dict, List, Optional
from uuid import UUID
from datetime import datetime, date
from pathlib import Path
import logging
from sqlalchemy.orm import Session, joinedload
from ..database.database import get_db
from ..models.models import (
    User, EmploymentHistory, Skill, Certification, CharacterStrength,
    Value, CulturePreference, CareerGoal, JobDescription, CompanyInformation
)
from ..core.config import settings

logger = logging.getLogger(__name__)

class GenerationService:
    """Service for building AI generation prompts and managing user data"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_applicant_information(self, user_id: UUID) -> Dict:
        """Retrieve basic applicant information"""
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError(f"User with ID {user_id} not found")
        
        return {
            "email": user.email,
            "created_at": user.created_at.strftime("%Y-%m-%d") if user.created_at else None
        }
    
    def get_user_with_all_data(self, user_id: UUID) -> User:
        """Retrieve user with all related data in a single optimized query"""
        user = self.db.query(User).options(
            joinedload(User.employment_history),
            joinedload(User.skills),
            joinedload(User.certifications),
            joinedload(User.character_strengths),
            joinedload(User.values),
            joinedload(User.culture_preferences),
            joinedload(User.career_goals)
        ).filter(User.id == user_id).first()
        
        if not user:
            raise ValueError(f"User with ID {user_id} not found")
        
        return user
    
    def _extract_experience_from_user(self, user: User) -> Dict:
        """Extract experience data from already-loaded user object (no additional queries)"""
        # Sort employment history by start date (descending)
        employment_history = sorted(user.employment_history,
                                  key=lambda x: x.start_date or date.min, reverse=True)

        # Sort certifications by issue date (descending)
        certifications = sorted(user.certifications,
                              key=lambda x: x.issue_date or date.min, reverse=True)
        
        return {
            "employment_history": [
                {
                    "job_title": job.job_title,
                    "company": job.company,
                    "start_date": job.start_date.strftime("%Y-%m") if job.start_date else None,
                    "end_date": job.end_date.strftime("%Y-%m") if job.end_date else "Present",
                    "description": job.responsibilities
                }
                for job in employment_history
            ],
            "skills": [
                {
                    "skill_name": skill.skill_name,
                    "proficiency_level": skill.proficiency_level,
                    "years_experience": skill.years_experience
                }
                for skill in user.skills
            ],
            "certifications": [
                {
                    "certification_name": cert.certification_name,
                    "issuing_organization": cert.issuing_organization,
                    "issue_date": cert.issue_date.strftime("%Y-%m") if cert.issue_date else None,
                    "expiry_date": cert.expiry_date.strftime("%Y-%m") if cert.expiry_date else None
                }
                for cert in certifications
            ],
            "character_strengths": [
                {
                    "strength_name": strength.strength_name,
                    "description": strength.description
                }
                for strength in user.character_strengths
            ]
        }
    
    def _extract_preferences_from_user(self, user: User) -> Dict:
        """Extract preferences data from already-loaded user object (no additional queries)"""
        return {
            "values": [
                {
                    "value_name": value.value_name,
                    "importance_rating": value.importance_rating,
                    "description": value.description
                }
                for value in user.values
            ],
            "culture_preferences": [
                {
                    "preference_type": pref.preference_type,
                    "importance_level": pref.importance_level,
                    "description": pref.description
                }
                for pref in user.culture_preferences
            ],
            "career_goals": [
                {
                    "goal_type": goal.goal_type,
                    "timeline": goal.timeline,
                    "description": goal.description
                }
                for goal in user.career_goals
            ]
        }
    
    def get_applicant_experience(self, user_id: UUID) -> Dict:
        """Retrieve all applicant experience data (optimized with single query)"""
        user = self.get_user_with_all_data(user_id)
        return self._extract_experience_from_user(user)
    
    def get_applicant_preferences(self, user_id: UUID) -> Dict:
        """Retrieve all applicant preference data (optimized with single query)"""
        user = self.get_user_with_all_data(user_id)
        return self._extract_preferences_from_user(user)
    
    def format_experience_for_prompt(self, experience_data: Dict) -> str:
        """Format experience data for prompt injection"""
        sections = []
        
        # Employment History
        if experience_data["employment_history"]:
            sections.append("## Employment History")
            for job in experience_data["employment_history"]:
                end_date = job["end_date"] if job["end_date"] != "Present" else "Present"
                sections.append(
                    f"**{job['job_title']}** at {job['company']} "
                    f"({job['start_date']} - {end_date})\n"
                    f"{job['description']}\n"
                )
        
        # Skills
        if experience_data["skills"]:
            sections.append("## Technical Skills")
            for skill in experience_data["skills"]:
                years_text = f" ({skill['years_experience']} years)" if skill['years_experience'] else ""
                sections.append(
                    f"- {skill['skill_name']} - {skill['proficiency_level']}{years_text}"
                )
        
        # Certifications
        if experience_data["certifications"]:
            sections.append("## Certifications")
            for cert in experience_data["certifications"]:
                expiry_text = f" (expires {cert['expiry_date']})" if cert['expiry_date'] else ""
                sections.append(
                    f"- {cert['certification_name']} from {cert['issuing_organization']} "
                    f"(issued {cert['issue_date']}){expiry_text}"
                )
        
        # Character Strengths
        if experience_data["character_strengths"]:
            sections.append("## Character Strengths")
            for strength in experience_data["character_strengths"]:
                desc_text = f": {strength['description']}" if strength['description'] else ""
                sections.append(f"- {strength['strength_name']}{desc_text}")
        
        return "\n\n".join(sections)
    
    def format_preferences_for_prompt(self, preferences_data: Dict) -> str:
        """Format preferences data for prompt injection"""
        sections = []
        
        # Values
        if preferences_data["values"]:
            sections.append("## Work Values (rated 1-5 importance)")
            for value in preferences_data["values"]:
                desc_text = f": {value['description']}" if value['description'] else ""
                sections.append(
                    f"- {value['value_name']} (importance: {value['importance_rating']}/5){desc_text}"
                )
        
        # Culture Preferences
        if preferences_data["culture_preferences"]:
            sections.append("## Culture Preferences")
            for pref in preferences_data["culture_preferences"]:
                desc_text = f": {pref['description']}" if pref['description'] else ""
                sections.append(
                    f"- {pref['preference_type']} (importance: {pref['importance_level']}){desc_text}"
                )
        
        # Career Goals
        if preferences_data["career_goals"]:
            sections.append("## Career Goals")
            for goal in preferences_data["career_goals"]:
                sections.append(
                    f"- {goal['goal_type']} ({goal['timeline']}): {goal['description']}"
                )
        
        return "\n\n".join(sections)

    def format_contact_info_for_prompt(self, applicant_info: Dict) -> str:
        """Format contact information for prompt injection"""
        sections = []

        # Contact Information
        sections.append("## Contact Information")

        name = applicant_info.get("full_name", "").strip()
        email = applicant_info.get("email", "").strip()

        if name:
            sections.append(f"**Name:** {name}")
        if email:
            sections.append(f"**Email:** {email}")

        # Ensure we always have some contact info
        if len(sections) == 1:  # Only header, no actual contact info
            sections.append("**Contact:** Information not available")

        # Add placeholders for future contact fields
        # sections.append("**Phone:** [Add phone field to User model]")
        # sections.append("**LinkedIn:** [Add linkedin_url field to User model]")
        # sections.append("**Address:** [Add address fields to User model]")

        return "\n".join(sections)

    def build_evaluation_prompt(
        self,
        user_id: UUID,
        job_description_id: UUID,
        company_info: Optional[Dict] = None
    ) -> str:
        """Build complete evaluation prompt by injecting user data into template"""

        # Debug logging (only active in development mode)
        if settings.debug_mode:
            logger.debug("Building evaluation prompt for user %s, job %s", user_id, job_description_id)

        # Get job description
        job_desc = self.db.query(JobDescription).filter(
            JobDescription.id == job_description_id
        ).first()
        if not job_desc:
            raise ValueError(f"Job description with ID {job_description_id} not found")
        
        # Get user data (optimized - single query for all related data)
        user = self.get_user_with_all_data(user_id)
        
        # Extract information from the loaded user object
        applicant_info = {
            "email": user.email,
            "created_at": user.created_at.strftime("%Y-%m-%d") if user.created_at else None
        }
        
        # Use optimized methods that work with the already-loaded user data
        experience_data = self._extract_experience_from_user(user)
        preferences_data = self._extract_preferences_from_user(user)
        
        # Format user data for prompt
        candidate_info = f"""## Candidate Information
{self.format_experience_for_prompt(experience_data)}

{self.format_preferences_for_prompt(preferences_data)}"""
        
        # Format job description and company info
        job_info = f"""## Job Description
**Position:** {job_desc.title}
**Company:** {job_desc.company}
**Job Description:**
{job_desc.description}"""

        
        if job_desc.company_url:
            job_info += f"\n**Company URL:** {job_desc.company_url}"
        
        if company_info:
            job_info += f"\n\n## Company Information\n{company_info}"
        
        # Load prompt template using secure config-based paths
        # Try debug version first, then fall back to normal version
        prompt_template_path = settings.prompts_dir / "job_evaluation_prompt_debug.md"

        if not prompt_template_path.exists():
            prompt_template_path = settings.prompts_dir / "job_evaluation_prompt.md"
        
        try:
            with open(prompt_template_path, 'r', encoding='utf-8') as f:
                template = f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"Prompt template not found at {prompt_template_path}")
        
        # Replace placeholders in template
        prompt = template.replace(
            "[INSERT REQUIRED CANDIDATE INFORMATION]",
            candidate_info
        ).replace(
            "[INSERT COMPLETE JOB DESCRIPTION AND COMPANY INFORMATION HERE]",
            job_info
        )

        # Debug logging (only active in development mode with safe information)
        if settings.debug_mode:
            logger.debug("Evaluation prompt built successfully. Template length: %d, Final prompt length: %d",
                        len(template), len(prompt))

        return prompt

    def build_cover_letter_prompt(
        self,
        user_id: UUID,
        job_description_id: UUID,
        style: str = "professional",
        length_words: int = 150,
        company_info: Optional[Dict] = None
    ) -> str:
        """Build complete cover letter prompt by injecting user data into template"""

        # Get job description
        job_desc = self.db.query(JobDescription).filter(
            JobDescription.id == job_description_id
        ).first()
        if not job_desc:
            raise ValueError(f"Job description with ID {job_description_id} not found")

        # Get user data (optimized - single query for all related data)
        user = self.get_user_with_all_data(user_id)

        # Extract information from the loaded user object
        applicant_info = {
            "email": user.email,
            "created_at": user.created_at.strftime("%Y-%m-%d") if user.created_at else None
        }

        # Use optimized methods that work with the already-loaded user data
        experience_data = self._extract_experience_from_user(user)
        preferences_data = self._extract_preferences_from_user(user)

        # Format user data for prompt
        candidate_info = f"""## Candidate Information
{self.format_experience_for_prompt(experience_data)}

{self.format_preferences_for_prompt(preferences_data)}"""

        # Format job description and company info
        job_info = f"""## Job Description
**Position:** {job_desc.title}
**Company:** {job_desc.company}
**Job Description:**
{job_desc.description}"""

        if job_desc.company_url:
            job_info += f"\n**Company URL:** {job_desc.company_url}"

        if company_info:
            job_info += f"\n\n## Company Information\n{company_info}"

        # Load cover letter prompt template using secure config-based paths
        prompt_template_path = settings.prompts_dir / "cover_letter_prompt.md"

        try:
            with open(prompt_template_path, 'r', encoding='utf-8') as f:
                template = f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"Cover letter prompt template not found at {prompt_template_path}")

        # Add style and length requirements to the template
        style_instruction = f"\n\n## Generation Requirements\n- **Style**: {style.title()}\n- **Length**: Exactly {length_words} words (strict requirement)\n"

        # Replace placeholders in template
        prompt = template.replace(
            "[INSERT REQUIRED CANDIDATE INFORMATION]",
            candidate_info
        ).replace(
            "[INSERT COMPLETE JOB DESCRIPTION AND COMPANY INFORMATION HERE]",
            job_info
        ) + style_instruction

        return prompt

    def build_cv_prompt(
        self,
        user_id: UUID,
        job_description_id: UUID,
        career_level: str = "Mid-Career Professional",
        length_pages: int = 1,
        company_info: Optional[Dict] = None
    ) -> str:
        """Build complete CV prompt by injecting user data into template"""

        # Get job description
        job_desc = self.db.query(JobDescription).filter(
            JobDescription.id == job_description_id
        ).first()
        if not job_desc:
            raise ValueError(f"Job description with ID {job_description_id} not found")

        # Get user data (optimized - single query for all related data)
        user = self.get_user_with_all_data(user_id)

        # Extract information from the loaded user object
        applicant_info = {
            "full_name": user.full_name or "",
            "email": user.email or "",
            "created_at": user.created_at.strftime("%Y-%m-%d") if user.created_at else None
        }

        # Use optimized methods that work with the already-loaded user data
        experience_data = self._extract_experience_from_user(user)
        preferences_data = self._extract_preferences_from_user(user)

        # Format contact information
        contact_info = self.format_contact_info_for_prompt(applicant_info)

        # Format user data for prompt
        candidate_info = f"""## Candidate Information
{contact_info}

{self.format_experience_for_prompt(experience_data)}

{self.format_preferences_for_prompt(preferences_data)}"""

        # Format job description and company info
        job_info = f"""## Job Description
**Position:** {job_desc.title}
**Company:** {job_desc.company}
**Job Description:**
{job_desc.description}"""

        if job_desc.company_url:
            job_info += f"\n**Company URL:** {job_desc.company_url}"

        if company_info:
            job_info += f"\n\n## Company Information\n{company_info}"

        # Load CV prompt template using secure config-based paths
        prompt_template_path = settings.prompts_dir / "standard_chronological_cv_prompt.md"

        try:
            with open(prompt_template_path, 'r', encoding='utf-8') as f:
                template = f.read()
        except FileNotFoundError:
            raise FileNotFoundError(f"CV prompt template not found at {prompt_template_path}")

        # Calculate character limit based on pages
        character_limits = {
            1: 3500,
            2: 7000,
            3: 10500
        }
        character_limit = character_limits.get(length_pages, 3500)

        # Add page length requirement to the template
        length_instruction = f"\n\n## CV Length Requirements\n- **Target Length**: {length_pages} page{'s' if length_pages > 1 else ''} (approximately {character_limit} characters)\n- **Critical**: The CV must not exceed {character_limit} characters to fit within {length_pages} page{'s' if length_pages > 1 else ''}.\n"

        # Replace placeholders in template
        prompt = template.replace(
            "[CAREER_LEVEL]",
            career_level
        ).replace(
            "[JOB_DESCRIPTION]",
            job_info
        ).replace(
            "[APPLICANT_INFORMATION]",
            candidate_info
        ) + length_instruction

        return prompt
