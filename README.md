# CropHive — Farm-to-Buyer Agricultural Marketplace

**Problem Statement:** SIH26033 — *"Multiple intermediaries reduce farmers earnings and increase consumer prices."*  
**Team:** Team Mavericks

## Repository Structure

```
CropHive/
├── backend/            # Django + DRF modular monolith
├── web/                # React + TypeScript + Vite + Tailwind web portal
├── mobile/             # Expo React Native mobile app (Farmer & Transporter)
├── ml/                 # Demand forecasting pipeline (Phase 7)
├── docs/               # Architecture, requirements, roadmap, and status docs
├── docker-compose.yml  # PostgreSQL/PostGIS, Redis, Backend, Web
└── .env.example        # Environment variable template
```

## Quick Start (Local Development)

### 1. Environment
Copy `.env.example` to `.env` at the repository root and adjust values as needed. By default, the backend falls back to SQLite when `DATABASE_URL` is empty.

### 2. Backend (Django)
```powershell
cd backend
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```
Run backend tests:
```powershell
cd backend
.\.venv\Scripts\pytest.exe -v
```
API docs: `http://127.0.0.1:8000/api/docs/`  
Health check: `http://127.0.0.1:8000/api/v1/health/`

### 3. Web Portal (React + Vite)
```powershell
cd web
npm install
npm run dev
```

### 4. Mobile App (Expo)
```powershell
cd mobile
npm install
npm start
```

## Documentation
- [Project Overview](docs/PROJECT_OVERVIEW.md)
- [Requirements & Traceability Matrix](docs/REQUIREMENTS.md)
- [System Architecture](docs/ARCHITECTURE.md)
- [Tech Stack](docs/TECH_STACK.md)
- [Implementation Roadmap](docs/IMPLEMENTATION_ROADMAP.md)
- [Feature Status Register](docs/FEATURE_STATUS.md)
- [Assumptions](docs/ASSUMPTIONS.md)
- [Risk Assessment](docs/RISKS.md)
