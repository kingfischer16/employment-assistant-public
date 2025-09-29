# Build and Deploy Locally

This command builds and deploys the Applyza application locally for testing with PostgreSQL database and Docker containerization.

## Prerequisites

- Docker and Docker Compose installed and running
- Python 3.11+ with pip
- Node.js 18+ and npm
- Git (for cloning and version control)

## Quick Start (Recommended)

### Method 1: Local Development (Recommended)

**This is the fastest and most reliable method for local testing.**

1. **Stop any conflicting Docker containers**
   ```bash
   docker stop employment-assistant-frontend-1 employment-assistant-backend-1 2>/dev/null || true
   ```

2. **Start PostgreSQL database only**
   ```bash
   docker run --name applyza-postgres \
     -e POSTGRES_DB=applyza_db \
     -e POSTGRES_USER=applyza_user \
     -e POSTGRES_PASSWORD=applyza_password \
     -p 5432:5432 -d postgres:15
   ```

3. **Initialize database** (first time only)
   ```bash
   cd api && pip install -r requirements.txt
   cd ../db && python init_db.py && python seed_data.py
   cd ..
   ```

4. **Start backend API** (Terminal 1)
   ```bash
   cd api
   python -m uvicorn main:app --reload --port 8000
   ```

5. **Start frontend** (Terminal 2)
   ```bash
   cd app
   npm install  # First time only
   npm start
   ```

6. **Access application**
   - Frontend: http://localhost:3000
   - API: http://localhost:8000
   - Test credentials: test@applyza.ai / XaR012c5#M

### Method 2: Full Docker Deployment

**Note**: Docker deployment may have port conflicts. Use Method 1 for reliable testing.

1. **Stop any existing containers**
   ```bash
   docker-compose down
   ```

2. **Build and start all services**
   ```bash
   docker-compose up --build -d
   ```

3. **Initialize database** (first time only)
   ```bash
   cd db && python init_db.py && python seed_data.py && cd ..
   ```

**Important**: If you get ERR_EMPTY_RESPONSE errors, Docker containers are likely conflicting with local development. Switch to Method 1.

## Access Points

After successful deployment:

- **Frontend Application**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Interactive API**: http://localhost:8000/redoc
- **PostgreSQL Database**: localhost:5432

## Test Credentials

- **Email**: test@applyza.ai
- **Password**: XaR012c5#M
- **Initial Tokens**: 25

## Verification Steps

1. **Test API Health**
   
   **Linux/macOS**:
   ```bash
   curl http://localhost:8000/
   # Expected: {"message": "Applyza API is running"}
   ```
   
   **Windows** (if curl fails):
   ```bash
   python -c "import requests; r = requests.get('http://localhost:8000/'); print(f'Status: {r.status_code}'); print(f'Response: {r.json()}')"
   ```

2. **Test Authentication**
   
   **Linux/macOS**:
   ```bash
   curl -X POST http://localhost:8000/api/auth/token \
     -H "Content-Type: application/x-www-form-urlencoded" \
     -d "username=test@applyza.ai&password=XaR012c5%23M"
   # Expected: {"access_token": "...", "token_type": "bearer"}
   ```
   
   **Windows** (if curl fails):
   ```bash
   python -c "import requests; auth_data = {'username': 'test@applyza.ai', 'password': 'XaR012c5#M'}; r = requests.post('http://localhost:8000/api/auth/token', data=auth_data); print(f'Status: {r.status_code}'); print('Success!' if r.status_code == 200 else r.text)"
   ```

3. **Test Frontend**
   - Navigate to http://localhost:3000
   - Login with test credentials
   - Navigate through sidebar sections

## Quick Test Workflow

1. **Login**: Navigate to http://localhost:3000 and login with test credentials
2. **Experience Management**: 
   - Add work history in Employment tab
   - Add skills in Skills tab (deletion now works correctly)
   - Add certifications and character strengths
3. **Preferences**: Set values, goals, culture preferences, deal-breakers  
4. **Applications**: Create job applications (generation features not yet implemented)
5. **Settings**: View account info and token balance

## Troubleshooting

### Common Issues

1. **Docker build timeout**
   - Use Method 2 (Hybrid Deployment)
   - Check Docker daemon memory allocation (increase if needed)

2. **PostgreSQL connection errors**
   ```bash
   # Check if PostgreSQL is running
   docker ps | grep postgres
   
   # View PostgreSQL logs
   docker logs employment-assistant-db-1
   ```

3. **API startup issues**
   ```bash
   # Check API logs
   cd api
   python -c "from main import app; print('API imports OK')"
   
   # Test database connection
   python -c "from app.database.database import engine; print('DB connection OK')"
   ```

4. **Frontend build issues**
   ```bash
   cd app
   rm -rf node_modules package-lock.json
   npm install
   npm start
   ```

### Service Logs

View container logs if using full Docker:
```bash
docker-compose logs frontend
docker-compose logs backend  
docker-compose logs db
```

### Complete Reset

To start fresh:
```bash
# Stop all services
docker-compose down -v

# Remove PostgreSQL data
docker volume rm employment-assistant_postgres_data 2>/dev/null || true

# Rebuild and start
docker-compose up --build -d
```

## Environment Configuration

Ensure `.env` file exists in root directory with:
```bash
# Copy example environment file
cp .env.example .env

# Edit .env file with your configuration
# DATABASE_URL is already configured for local PostgreSQL
```

## Current Application Features

### ✅ Working Features
- User authentication (JWT-based)
- PostgreSQL database with full CRUD operations
- Employment history management
- Skills management (all CRUD operations)
- Preferences system
- Token balance tracking
- Responsive UI with sidebar navigation

### ⚠️ Known Issues
- Skills deletion in frontend calls wrong API endpoint (backend works correctly)
- bcrypt version warning (non-blocking)

### 🚧 Not Yet Implemented
- LLM integration for content generation
- Company information scraping  
- PDF export functionality
- Payment system integration
- LinkedIn profile import

## Development Mode

For active development with hot reload:

**Terminal 1 - PostgreSQL**:
```bash
docker run --name applyza-postgres \
  -e POSTGRES_DB=applyza_db \
  -e POSTGRES_USER=applyza_user \
  -e POSTGRES_PASSWORD=applyza_password \
  -p 5432:5432 -d postgres:15
```

**Terminal 2 - Backend**:
```bash
cd api
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

**Terminal 3 - Frontend**:  
```bash
cd app
npm install
npm start
```

**Terminal 4 - Database Setup** (first time only):
```bash
cd db
python init_db.py
python seed_data.py
```

## Stopping Services

**Full Docker**:
```bash
docker-compose down
```

**Hybrid/Manual**:
```bash
# Stop PostgreSQL container
docker stop applyza-postgres
docker rm applyza-postgres

# Stop API and frontend with Ctrl+C in their terminals
```

**Remove data volumes** (complete reset):
```bash
docker-compose down -v
```

## Production Deployment Notes

This setup uses:
- PostgreSQL 15 with proper UUID support
- Production-ready database architecture
- JWT authentication system
- RESTful API design
- React frontend with responsive design

Ready for deployment to Azure Static Web Apps + Azure Functions when features are complete.