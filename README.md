# Applyza - AI-Powered Job Application Assistant

Applyza is an intelligent job application assistant that evaluates job fit and generates tailored CVs and cover letters using AI. The platform helps job seekers apply more strategically by analyzing their experience against job requirements and creating customized application materials.

## Features

- **Job Fit Evaluation**: AI-powered analysis of how well your experience matches job requirements
- **Tailored CV Generation**: Create custom CVs optimized for specific positions
- **Cover Letter Writing**: Generate personalized cover letters based on job descriptions and your profile
- **Experience Management**: Organize your work history, skills, and certifications
- **Preferences Setup**: Define your career goals and values
- **Token-Based System**: Pay-per-use model with transparent pricing

## Architecture

- **Frontend**: React.js with responsive design (mobile-first)
- **Backend**: Python FastAPI with type hints and Pydantic validation
- **Database**: PostgreSQL with Docker containerization
- **LLM**: Google Gemini Flash (MVP) → Azure AI (production)
- **Authentication**: JWT-based with OAuth integration planned

## Quick Start

### Prerequisites

- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.12+ (for local development)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd employment-assistant
   ```

2. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration (especially GEMINI_API_KEY)
   ```

3. **Start with Docker Compose**
   ```bash
   docker-compose up --build
   ```

4. **Initialize the database** (first time only)
   ```bash
   # In a new terminal
   cd db
   python init_db.py
   python seed_data.py  # Creates test user: test@applyza.ai / password123
   ```

5. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

### Manual Setup (Without Docker)

If you prefer to run services separately:

1. **Backend Setup**
   ```bash
   cd api
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```

2. **Frontend Setup**
   ```bash
   cd app
   npm install
   npm start
   ```

3. **Database Setup**
   ```bash
   cd db
   python init_db.py
   python seed_data.py
   ```

## Project Structure

```
employment-assistant/
├── app/                 # React frontend
│   ├── public/         # Static assets
│   ├── src/
│   │   ├── components/ # Reusable UI components
│   │   ├── pages/      # Page components
│   │   ├── context/    # React context providers
│   │   └── utils/      # Utility functions
│   ├── package.json
│   └── Dockerfile
├── api/                 # FastAPI backend
│   ├── app/
│   │   ├── core/       # Configuration
│   │   ├── database/   # Database connection
│   │   ├── models/     # SQLAlchemy models
│   │   ├── routers/    # API endpoints
│   │   └── services/   # Business logic
│   ├── requirements.txt
│   └── Dockerfile
├── db/                  # Database setup
│   ├── init_db.py      # Database initialization
│   ├── seed_data.py    # Sample data creation
│   └── schema.sql      # Database schema reference
├── docker-compose.yml   # Development environment
├── .env.example        # Environment variables template
└── README.md
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/token` - Login and get access token

### User Management
- `GET /api/users/me` - Get current user profile

### Experience Management
- `GET /api/experience/` - Get user experience
- `POST /api/experience/` - Add new experience entry

### Preferences
- `GET /api/preferences/` - Get user preferences
- `POST /api/preferences/` - Add new preference

### Applications
- `GET /api/applications/` - Get user job applications
- `POST /api/applications/` - Create new job application

## Development

### Database Migrations

The project uses SQLAlchemy models with automatic table creation. For production, consider using Alembic for migrations:

```bash
cd api
alembic init alembic
# Configure alembic.ini and create migrations
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head
```

### Adding New Features

1. **Backend**: Add models in `api/app/models/`, endpoints in `api/app/routers/`, and business logic in `api/app/services/`
2. **Frontend**: Create components in `app/src/components/` and pages in `app/src/pages/`
3. **Database**: Update models and run migrations

### Testing

```bash
# Backend tests (to be implemented)
cd api
pytest

# Frontend tests
cd app
npm test
```

## Deployment

### Development
- Uses PostgreSQL database with Docker containerization
- Local Docker Compose setup with dedicated database service
- Hot reload for both frontend and backend
- Persistent data storage with Docker volumes

### Production (Planned)
- Azure Static Web Apps (frontend)
- Azure Functions (backend)
- Azure Database for PostgreSQL
- Azure Key Vault for secrets

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests and ensure code quality
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Roadmap

- [x] Basic project structure and authentication
- [x] PostgreSQL database with Docker containerization
- [x] User experience and preferences management
- [x] Employment history and skills management
- [ ] Core generation features (evaluation, CV, cover letter)
- [ ] LLM integration with Google Gemini
- [ ] Payment system and token management
- [ ] Company information scraping
- [ ] LinkedIn profile import
- [ ] PDF export functionality
- [ ] Multi-language support
- [ ] Azure deployment

## Support

For questions and support, please open an issue on GitHub or contact the development team.
