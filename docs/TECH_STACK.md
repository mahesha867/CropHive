# CropHive — Technology Stack

## 1. Selected Stack & Justification

| Layer | Technology | Justification |
| --- | --- | --- |
| **Backend Framework** | Python 3.14 + Django 5.2+ + Django REST Framework | Rapid, batteries-included modular monolith with strong ORM, migrations, admin, and transaction support. |
| **API Docs** | `drf-spectacular` (OpenAPI 3) | Auto-generates accurate Swagger/OpenAPI specs directly from DRF serializers and views. |
| **Auth** | `djangorestframework-simplejwt` | Stateless, mobile- and web-friendly JWT authentication with refresh rotation. |
| **Database (Target)** | PostgreSQL 16 + PostGIS 3.4 | ACID transactions, `SELECT FOR UPDATE` row locking, and native geospatial queries for farm/logistics proximity. |
| **Database (Local Dev Fallback)** | SQLite 3 (built into Python) + Haversine distance helper | Local environment currently lacks PostgreSQL/Docker; SQLite enables immediate local testing and CI without blocking. |
| **Cache / Async** | Redis 7 + Celery (optional toggle `CELERY_ENABLED`) | Handles scheduled ML forecasting, notifications, and batch aggregation when Redis is running; synchronous fallback for local dev. |
| **Web Frontend** | React 18 + TypeScript + Vite + Tailwind CSS | Fast build, strict type safety, utility-first responsive design system. |
| **Web State & Forms** | TanStack Query + React Hook Form + Zod + React Router + Recharts | Declarative server-state caching, schema-validated forms, and clean data visualization. |
| **Mobile App** | React Native + Expo + TypeScript + Expo Router | Cross-platform farmer/buyer mobile experience with offline-tolerant patterns and native touch targets. |
| **Machine Learning** | Pandas, NumPy, Scikit-learn, Statsmodels | Stable, reproducible time-series & regression forecasting without fragile C++ build dependencies (avoiding Prophet on Python 3.14 Windows unless verified). |
| **Containerization** | Docker + Docker Compose | Reproducible PostgreSQL+PostGIS, Redis, Backend, and Web deployment when Docker is available. |

## 2. Environment Compatibility Notes (Phase 0 Discovery)

1. **Python 3.14.4:** Installed and verified in sandbox. Package versions will be pinned in `backend/requirements.txt` after verifying wheel compatibility on Python 3.14.
2. **Node.js:** Present at `C:\Users\HP\AppData\Local\pi-node\current`. Requires running outside the restricted sandbox (`BypassSandbox: true`) or standard terminal on Windows.
3. **PostgreSQL / PostGIS / Redis / Docker:** Not installed locally. `settings.py` will read `DATABASE_URL` and default to SQLite for zero-friction local execution, while `docker-compose.yml` provides the full PostgreSQL+PostGIS+Redis stack.
