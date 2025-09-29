# CLAUDE.md - Employment Assistant (Applyza)

## Project Overview
Applyza is an AI-powered job application assistant that evaluates job fit and generates tailored CVs and cover letters. This is a monorepo containing a React frontend, Python FastAPI backend, and SQL database.

**Repository:** `employment-assistant`  
**Target URL:** `https://www.applyza.ai`  
**Development Phase:** Alpha MVP (PostgreSQL + Docker) → Beta (Azure deployment)

## Development Principles
- **Plan before executing**: Always discuss the plan and create to-do lists before implementing features
- **Concise solutions**: Avoid overcomplicating or writing excessive code
- **Security first**: User data protection is paramount - implement proper validation, sanitization, and authentication
- **Error-free code**: Write robust code that meets specifications without bugs or vulnerabilities
- **Mobile-first**: Frontend must work seamlessly on both mobile and desktop

## Architecture

### Folder Structure
```
employment-assistant/
├── app/                 # React frontend
├── api/                 # Python FastAPI backend
├── db/                  # Database schemas, migrations, seeds
├── docker-compose.yml   # Local development environment
├── .env.example         # Environment variables template
└── README.md           # Project documentation
```

### Technology Stack
- **Frontend**: React.js (latest stable), responsive design, modern CSS/styling
- **Backend**: Python 3.12, FastAPI, Pydantic models, type hints
- **Database**: PostgreSQL (local development) → Azure Database for PostgreSQL (production)
- **Authentication**: Custom OAuth implementation with Azure integration
- **LLM**: Google Gemini Flash (MVP) → Azure AI endpoints (production)
- **Deployment**: Azure Static Web Apps (frontend), Azure Functions (backend)

## Database Architecture

### Core Tables
1. **users** - User accounts and basic information
2. **employment_history** - Work history with specific job details
3. **skills** - Technical and professional skills with proficiency levels
4. **certifications** - Professional certifications and credentials
5. **character_strengths** - Personal strengths and attributes
6. **values** - Work values with importance ratings (1-5 scale)
7. **culture_preferences** - Workplace culture preferences
8. **career_goals** - Short-term and long-term career objectives
9. **payment** - Payment methods and billing information
10. **transactions** - Token credits/debits with full audit trail
11. **job_descriptions** - Uploaded job postings (cases)
12. **company_information** - Scraped company data
13. **generated_evaluations** - AI-generated job fit assessments
14. **generated_cv** - AI-generated tailored CVs
15. **generated_cover_letters** - AI-generated cover letters

### Database Requirements
- Use SQLAlchemy ORM for database abstraction and migrations
- All tables use UUID primary keys
- Implement proper foreign key relationships
- Store long text content in database initially (consider file storage later)
- Include version tracking for generated content

## Security Requirements

### Data Protection
- Never store plain text passwords
- Sanitize all user inputs
- Validate data with Pydantic models
- Implement proper CORS policies
- Use parameterized queries to prevent SQL injection
- Encrypt sensitive data at rest

### Authentication
- Implement OAuth 2.0 with providers (LinkedIn, Google, Microsoft)
- Use secure session management
- Implement proper logout functionality
- Rate limiting on API endpoints
- Token-based API authentication

### LLM API Security
- Never log user data in LLM requests
- Use private endpoints only
- Implement request/response validation
- Handle API failures gracefully

## Core Features Implementation

### User Experience Flow
1. **Profile Setup**: Import from LinkedIn or manual entry (Experience section)
2. **Preferences Setup**: Values, goals (Preferences section)
3. **Job Analysis**: Upload job description, generate evaluation and strategy
4. **Content Generation**: Create tailored CV and cover letter
5. **Export**: Download PDF CV and copy cover letter

### Token System
- 1 token = 1 generation event (evaluation, CV, or cover letter)
- Track all transactions with full audit trail
- Implement usage limits and billing integration
- Handle insufficient tokens gracefully

### Generation Workflow
1. Build prompts from user data + job description
2. Call LLM API with structured output requirements
3. Parse and validate LLM response
4. Store generated content with version tracking
5. Allow user editing and saving of generated content
6. Enable PDF export for CVs

## Frontend Requirements

### React Implementation
- Use modern React with hooks and functional components
- Implement responsive sidebar navigation (Experience, Preferences, Applications, Settings)
- Create tabbed interfaces within each section
- Ensure mobile-first responsive design
- Use modern state management (Context API or Redux Toolkit)
- Implement proper error boundaries and loading states

### UI/UX Standards
- Clean, modern, professional interface
- Intuitive navigation and user flow
- Progress indicators for long operations
- Toast notifications for user feedback
- Accessible design (WCAG compliance)
- Fast loading times and smooth animations

## Backend Requirements

### FastAPI Implementation
- Use type hints throughout
- Implement Pydantic models for all data validation
- Create proper API documentation with OpenAPI
- Handle exceptions gracefully with proper HTTP status codes
- Implement logging for debugging and monitoring
- Use dependency injection for database connections

### Key API Functions
```python
# Prompt building
build_evaluation_prompt(user_data, job_desc, company_info)
build_cover_letter_prompt(user_data, job_desc, options)
build_cv_prompt(user_data, job_desc, options)

# Data retrieval
get_applicant_information(user_id: UUID)
get_applicant_experience(user_id: UUID)
get_applicant_preferences(user_id: UUID)

# Transaction management
register_transaction_debit(user_id, generation_type, content_id)
register_transaction_credit(user_id, credit_amount)

# External integrations
scrape_company_info(company_url: str)
scrape_linkedin_profile(linkedin_url: str)
invoke_llm(prompt: str) -> str
```

## Development Workflow

### Planning Process
1. **Feature Planning**: Create detailed to-do lists before implementation
2. **Database Design**: Plan schema changes carefully
3. **API Design**: Define endpoints and data models first
4. **Frontend Mockups**: Plan component structure and user flow
5. **Security Review**: Consider security implications of each feature

### Code Standards
- **Python**: Use Black formatter, type hints, docstrings
- **React**: Use ESLint/Prettier, consistent component structure
- **Git**: Meaningful commit messages, feature branches
- **Documentation**: Update README and API docs with changes

### Testing Strategy
- **Unit Tests**: Test business logic and utility functions
- **Integration Tests**: Test API endpoints and database operations
- **Manual Testing**: User flow testing for UI/UX
- **No library testing**: Focus on custom code only

## Environment Setup

### Local Development
- Use Docker Compose for consistent development environment
- Environment variables for all configuration
- PostgreSQL database with Docker containerization
- Hot reload for both frontend and backend
- Persistent data storage with Docker volumes

### Production Deployment
- Azure Static Web Apps for React frontend
- Azure Functions for FastAPI backend
- Azure Database for PostgreSQL for data storage
- Azure Key Vault for secrets management

## LLM Integration Guidelines

### Prompt Engineering
- Use structured prompts with clear instructions
- Include user context and job requirements
- Request structured output when possible
- Handle varying response formats gracefully

### API Management
- Implement retry logic with exponential backoff
- Cache responses when appropriate
- Monitor usage and costs
- Handle rate limits and quotas

### Content Generation
- Validate generated content before storage
- Allow user editing of AI-generated content
- Version tracking for iterative improvements
- Export functionality for generated documents

## Performance Requirements
- Fast initial page load (< 3 seconds)
- Responsive UI interactions (< 200ms)
- LLM generation feedback (progress indicators)
- Efficient database queries
- Proper caching strategies

## Monitoring and Analytics
- Log application errors and performance metrics
- Track user engagement and feature usage
- Monitor LLM API usage and costs
- Database performance monitoring

## Migration Planning
- Design database adapters for easy migration
- Plan deployment strategy for production
- Consider data migration scripts
- Test scaling scenarios

---

## Current Development Priority
**Phase 1 (Alpha MVP)**: Core functionality with PostgreSQL database, Docker containerization, basic authentication, and user data management interface.

**Current Status**: 
✓ Project structure and Docker environment complete
✓ PostgreSQL database with proper UUID support
✓ Authentication system implemented
✓ User profile and experience management
✓ Responsive frontend with core user flows

**Next Steps**: 
1. Complete remaining user interface components
2. Build LLM integration for content generation
3. Implement generation workflow and token system