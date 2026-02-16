# HealthIntelligence AI - Implementation Guide

## Project Structure

```
healthintelligence-ai/
├── backend/                    # FastAPI Backend
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI application entry
│   │   ├── config.py          # Configuration settings
│   │   ├── database.py        # Database connection
│   │   ├── models.py          # SQLAlchemy models
│   │   ├── schemas.py         # Pydantic schemas
│   │   ├── routers/           # API route handlers
│   │   │   ├── auth.py
│   │   │   ├── patients.py
│   │   │   ├── predictions.py
│   │   │   ├── monitoring.py
│   │   │   ├── alerts.py
│   │   │   ├── analytics.py
│   │   │   └── chatbot.py
│   │   ├── services/          # Business logic
│   │   │   └── ai_service.py
│   │   ├── middleware/        # Custom middleware
│   │   │   ├── rate_limiter.py
│   │   │   └── logging.py
│   │   └── websocket/         # WebSocket handlers
│   │       └── connection_manager.py
│   └── requirements.txt
│
├── ai-service/                 # AI Microservice
│   ├── main.py                # FastAPI AI service
│   ├── models/
│   │   ├── predictor.py       # Health prediction models
│   │   ├── chatbot.py         # Medical chatbot
│   │   └── nlp.py             # NLP processing
│   └── requirements.txt
│
├── frontend/                   # React Frontend
│   ├── src/
│   │   ├── App.tsx
│   │   ├── components/
│   │   │   ├── MainLayout.tsx
│   │   │   ├── ProtectedRoute.tsx
│   │   │   ├── theme-provider.tsx
│   │   │   └── theme-toggle.tsx
│   │   ├── contexts/
│   │   │   └── AuthContext.tsx
│   │   ├── pages/
│   │   │   ├── Login.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Patients.tsx
│   │   │   ├── PatientDetail.tsx
│   │   │   ├── Monitoring.tsx
│   │   │   ├── Predictions.tsx
│   │   │   ├── Alerts.tsx
│   │   │   ├── Analytics.tsx
│   │   │   ├── Chatbot.tsx
│   │   │   └── Settings.tsx
│   │   └── services/
│   │       ├── api.ts
│   │       ├── auth.ts
│   │       ├── patients.ts
│   │       ├── dashboard.ts
│   │       ├── monitoring.ts
│   │       ├── predictions.ts
│   │       ├── alerts.ts
│   │       └── chatbot.ts
│   └── package.json
│
├── docker/                     # Docker configurations
│   ├── Dockerfile.backend
│   └── Dockerfile.ai-service
│
├── docker-compose.yml          # Full stack orchestration
├── .env.example                # Environment variables template
├── README.md                   # Project documentation
└── docs/
    ├── HACKATHON_SUBMISSION.md
    └── IMPLEMENTATION_GUIDE.md
```

---

## Quick Start Commands

### 1. Full Stack with Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Reset database
docker-compose down -v
docker-compose up -d
```

### 2. Backend Development

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run tests
pytest
```

### 3. AI Service Development

```bash
cd ai-service

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Start AI service
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

### 4. Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Run tests
npm test
```

---

## API Documentation

### Authentication Endpoints

```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "admin@healthintelligence.com",
  "password": "admin123"
}

Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": 1,
    "email": "admin@healthintelligence.com",
    "first_name": "Admin",
    "last_name": "User",
    "role": "admin"
  }
}
```

### Patient Endpoints

```http
# List patients
GET /api/patients?page=1&page_size=20&search=john
Authorization: Bearer <token>

# Create patient
POST /api/patients
Authorization: Bearer <token>
Content-Type: application/json

{
  "first_name": "John",
  "last_name": "Doe",
  "date_of_birth": "1980-05-15",
  "gender": "male",
  "email": "john.doe@email.com",
  "phone": "+1234567890"
}

# Get patient details
GET /api/patients/1
Authorization: Bearer <token>

# Update patient
PUT /api/patients/1
Authorization: Bearer <token>
Content-Type: application/json

{
  "phone": "+0987654321"
}

# Delete patient
DELETE /api/patients/1
Authorization: Bearer <token>
```

### Prediction Endpoints

```http
# Generate predictions
POST /api/predictions/generate
Authorization: Bearer <token>
Content-Type: application/json

{
  "patient_id": 1,
  "prediction_types": ["disease_risk", "readmission"],
  "include_explanation": true
}

Response:
{
  "patient_id": 1,
  "predictions": [
    {
      "id": 1,
      "condition": "Cardiovascular Disease",
      "risk_level": "medium",
      "risk_score": 45.5,
      "confidence": 0.85,
      "factors": [...],
      "explanation": "...",
      "recommendations": [...]
    }
  ],
  "generated_at": "2024-01-15T10:30:00Z"
}
```

---

## Database Schema

### Core Tables

```sql
-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    role VARCHAR(20) DEFAULT 'patient',
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Patients table
CREATE TABLE patients (
    id SERIAL PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    gender VARCHAR(20) NOT NULL,
    blood_type VARCHAR(5),
    email VARCHAR(255),
    phone VARCHAR(20),
    medical_history JSONB DEFAULT '[]',
    allergies TEXT[] DEFAULT '{}',
    medications JSONB DEFAULT '[]',
    chronic_conditions TEXT[] DEFAULT '{}',
    provider_id INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Vital signs table
CREATE TABLE vital_signs (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    heart_rate INTEGER,
    blood_pressure_systolic INTEGER,
    blood_pressure_diastolic INTEGER,
    temperature FLOAT,
    oxygen_saturation FLOAT,
    measured_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Predictions table
CREATE TABLE predictions (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    prediction_type VARCHAR(50) NOT NULL,
    condition VARCHAR(100) NOT NULL,
    risk_level VARCHAR(20) NOT NULL,
    risk_score FLOAT NOT NULL,
    confidence FLOAT NOT NULL,
    factors JSONB DEFAULT '[]',
    explanation TEXT,
    recommendations JSONB DEFAULT '[]',
    predicted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Alerts table
CREATE TABLE alerts (
    id SERIAL PRIMARY KEY,
    patient_id INTEGER REFERENCES patients(id),
    alert_type VARCHAR(50) NOT NULL,
    severity VARCHAR(20) NOT NULL,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    status VARCHAR(20) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

## Environment Variables

### Required Variables

```bash
# Application
DEBUG=false
SECRET_KEY=your-secret-key-here

# Database
DATABASE_URL=postgresql+asyncpg://user:pass@host:5432/dbname

# AI Service
AI_SERVICE_URL=http://localhost:8001
```

### Optional Variables

```bash
# Redis (for caching)
REDIS_URL=redis://localhost:6379/0

# FHIR Integration
FHIR_BASE_URL=https://fhir-server.example.com
FHIR_CLIENT_ID=your-client-id
FHIR_CLIENT_SECRET=your-client-secret

# Monitoring
LOG_LEVEL=INFO
METRICS_ENABLED=true
```

---

## Deployment Checklist

### Pre-Deployment

- [ ] All tests passing
- [ ] Environment variables configured
- [ ] Database migrations applied
- [ ] SSL certificates ready
- [ ] Domain configured

### Production Deployment

- [ ] Use production database
- [ ] Enable HTTPS
- [ ] Configure rate limiting
- [ ] Set up monitoring
- [ ] Configure backups
- [ ] Enable audit logging

### Post-Deployment

- [ ] Health checks passing
- [ ] API documentation accessible
- [ ] Frontend loading correctly
- [ ] Database connections stable
- [ ] AI service responding

---

## Troubleshooting

### Common Issues

#### Database Connection Failed
```bash
# Check PostgreSQL is running
docker-compose ps

# Check logs
docker-compose logs postgres

# Reset database
docker-compose down -v
docker-compose up -d postgres
```

#### AI Service Not Responding
```bash
# Check AI service logs
docker-compose logs ai-service

# Restart AI service
docker-compose restart ai-service
```

#### Frontend Build Errors
```bash
cd frontend

# Clear node_modules
rm -rf node_modules package-lock.json

# Reinstall dependencies
npm install

# Build again
npm run build
```

---

## Performance Optimization

### Database
- Use connection pooling (PgBouncer)
- Add indexes on frequently queried columns
- Implement query caching with Redis

### API
- Enable response compression
- Use async database drivers
- Implement request batching

### Frontend
- Enable code splitting
- Use lazy loading for routes
- Optimize images and assets

---

## Security Best Practices

1. **Use strong passwords** for all accounts
2. **Enable HTTPS** in production
3. **Rotate secrets** regularly
4. **Monitor logs** for suspicious activity
5. **Keep dependencies** up to date
6. **Use parameterized queries** to prevent SQL injection
7. **Validate all inputs** on server side
8. **Implement rate limiting** to prevent abuse

---

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests
5. Submit a pull request

---

## Support

For support, email team@healthintelligence.ai or join our Slack channel.
