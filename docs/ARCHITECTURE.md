# CropHive — System Architecture

## 1. Architectural Style

CropHive follows a **Modular Monolith** architecture on the backend (Django + DRF), paired with dedicated TypeScript client applications (React Web Portal and Expo React Native Mobile App) and a separated Python ML pipeline (`ml/`). This avoids premature microservice overhead while enforcing strict domain boundaries between business modules.

## 2. Logical Layers

```
┌──────────────────────────────────────────────────────────────────────┐
│                           A. CLIENT LAYER                            │
│  1. Farmer / FPO Mobile App (Expo RN)   2. Buyer Web Portal (React)  │
│  3. FPO & Admin Web Dashboards          4. Low-Bandwidth / i18n UI   │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │ HTTPS / REST JSON (v1)
┌──────────────────────────────────▼───────────────────────────────────┐
│                    B. API & INTEROPERABILITY LAYER                   │
│  • JWT / Session Auth & RBAC       • DRF Throttling / Rate Limiting  │
│  • OpenAPI 3 Schema (drf-spectacular) • Standardized Error Envelope  │
│  • ONDC Interoperability Adapter (Phase 8+ Milestone, Simulated)     │
└──────────────────────────────────┬───────────────────────────────────┘
                                   │
┌──────────────────────────────────▼───────────────────────────────────┐
│                      C. CORE BUSINESS MODULES                        │
│  users       │ farmers     │ buyers      │ crops       │ pricing     │
│  quality     │ orders      │ aggregation │ logistics   │ forecasting │
│  payments    │ credit      │ storage     │ trust       │ notifications│
└──────────┬───────────────────────────────────────────┬───────────────┘
           │                                           │
┌──────────▼───────────────────────┐     ┌─────────────▼───────────────┐
│        D. DATA LAYER             │     │  E. EXTERNAL ADAPTER LAYER  │
│  • PostgreSQL + PostGIS (prod)   │     │  • Agmarknet / MSP (Sim)    │
│  • SQLite fallback (local dev)   │     │  • Weather / Festivals (Sim)│
│  • Redis (cache & Celery broker) │     │  • UPI / Escrow (Sandbox)   │
│  • Local/S3 Media Storage        │     │  • NBFC / Cold Storage (Sim)│
└──────────────────────────────────┘     └─────────────────────────────┘
```

## 3. Core Lifecycle & Module Dependencies

```
users (RBAC) ──► farmers / buyers / transporters
                     │
                     ▼
              crops (Listing) ◄──── pricing (PriceRecommendation)
                     │                     ▲
                     ▼                     │
              quality (Verification)   forecasting (ML Demand)
                     │
                     ▼
              orders (Reservation) ──► aggregation (Bulk Grouping)
                     │                        │
                     └──────────┬─────────────┘
                                ▼
                         logistics (Shipment & Delivery)
                                │
                                ▼
                         payments (Settlement) ──► trust (Ratings & Disputes)
```

- **Supporting Modules:** `storage` (links to `farmers` and `crops`), `credit` (links to `farmers` and `orders`), `notifications` (event-driven from `orders`, `quality`, `payments`, `disputes`), `audit` (cross-cutting `AuditLog`).

## 4. External Integration Contract Pattern

Every external adapter in `backend/integrations/` implements a uniform Python interface:
1. **Input/Output Typed Contracts** (dataclasses / Pydantic / DRF serializers).
2. **Explicit Mode Flag:** `LIVE` vs `SIMULATED` (all uncredentialed integrations run in `SIMULATED` mode and attach `is_simulated=True` + `source_timestamp` to responses).
3. **Resilience:** Configurable timeouts, structured logging, and deterministic fallback behavior.

## 5. Security Architecture

- **Authentication:** Short-lived JWT access tokens + refresh tokens (via `djangorestframework-simplejwt`), Argon2/PBKDF2 password hashing.
- **Authorization:** Server-side DRF permission classes (`IsFarmer`, `IsFPOManager`, `IsBuyer`, `IsTransporter`, `IsAdmin`) plus object-level ownership checks (e.g., FPO managers only verify/view farmers in their FPO).
- **Server-Side Truth:** All order totals, inventory deductions, recommended prices, and payment settlements are computed and verified on the server inside `transaction.atomic()`.
