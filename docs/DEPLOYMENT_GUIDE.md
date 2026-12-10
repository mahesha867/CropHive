# CropHive — Deployment & Setup Guide

## 1. Local Development (SQLite Fallback)

```powershell
# 1. Copy environment template
copy .env.example .env

# 2. Backend migrations, seed data & server
cd backend
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo_data
.\.venv\Scripts\python.exe manage.py runserver

# 3. Refresh ML artifacts & load forecasts (optional)
cd ..\ml
..\backend\.venv\Scripts\python.exe train_and_evaluate.py

# 4. Web Portal (separate terminal)
cd ..\web
npm install
npm run dev
```

### Demo Accounts Created by `seed_demo_data`
- **Admin:** `admin_demo` / `CropHiveAdmin123!`
- **FPO Manager:** `kaveri_fpo` / `CropHiveDemo123!`
- **Farmers:** `selvam_farmer`, `patil_farmer`, `singh_farmer` / `CropHiveDemo123!`
- **Buyer:** `freshmart_buyer` / `CropHiveDemo123!`

## 2. Containerized Deployment (PostgreSQL + PostGIS + Redis)

```bash
cp .env.example .env
# Update DJANGO_SECRET_KEY, DJANGO_DEBUG=False, and DATABASE_URL in .env
docker compose up --build
```
