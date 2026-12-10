# CropHive — Implementation Roadmap & Task Register

## Phase-by-Phase Execution Plan

| Phase | Scope | Exit Criteria |
| --- | --- | --- |
| **Phase 0** | Workspace discovery, architecture, requirements, DB proposal, risks | All 8 Phase 0 docs created; user approval received |
| **Phase 1** | Repo structure, Django + Vite + Expo foundations, Docker Compose, logging, healthcheck, test runner | Backend, Web, and Mobile skeletons boot cleanly; baseline tests pass |
| **Phase 2** | Database schema, migrations, User/RBAC, Farmer/FPO/Buyer/Transporter profiles | Auth + role/object permission tests pass |
| **Phase 3** | Crop catalog, listings, image uploads, search/filter/sort marketplace, price references | Farmer creates listing → Buyer discovers via API & Web UI |
| **Phase 4** | Orders, atomic inventory reservation, state machine, 5-point quality verification & evidence | E2E Scenario A passes; overselling prevented |
| **Phase 5** | Dynamic Pricing Advisor (transparent breakdown) & Order Aggregation (bulk grouping) | E2E Scenario B & D pass; independent pricing unit tests pass |
| **Phase 6** | Logistics: vehicles, capacity-aware shared truckload routing, shipment tracking, delivery confirmation | Multi-farmer pickup scenario & route tagging verified |
| **Phase 7** | ML Demand Forecasting pipeline (synthetic/public dataset, baseline vs model, evaluation, API + UI) | Held-out evaluation metrics logged; forecasts served in UI |
| **Phase 8** | Sandbox payments/escrow, micro-credit, cold storage, ratings/disputes, i18n (`en`, `ta`, `hi`), voice fallback, notifications | E2E Scenarios C & E pass; all simulated modules labelled |
| **Phase 9** | End-to-end integration, security hardening, responsive UI checks, seed-data reproducibility | All cross-module workflows & security tests pass |
| **Phase 10** | Final ER diagram, API docs, test reports, deployment guide, demo walkthrough | Zero critical test failures; acceptance criteria met |

---

## Prioritized Task Register

| Task ID | Description | Priority | Dependencies | Status | Verification Method |
| --- | --- | --- | --- | --- | --- |
| T-001 | Phase 0 Discovery & Documentation | P0 | None | DONE | Docs reviewed & approved |
| T-002 | Monorepo & Django/React/Expo/Docker scaffolding | P0 | T-001 | DONE | Apps boot & healthcheck 200 |
| T-003 | Core User, JWT Auth & RBAC permissions | P0 | T-002 | DONE | Unauthorized/role boundary tests |
| T-004 | Farmer, FPO & Buyer Profile modules | P0 | T-003 | DONE | Profile CRUD + FPO scope tests |
| T-005 | Crop Catalog, Listings & Atomic Stock Reservation | P0 | T-004 | PENDING | Concurrent order / oversell tests |
| T-006 | Buyer Marketplace (Search, Filter, Sort, Detail) | P0 | T-005 | DONE | API + Web integration tests |
| T-007 | 5-Point Quality Verification & Evidence Audit | P0 | T-005 | PENDING | FPO verification workflow tests |
| T-008 | Order Lifecycle State Machine & Event History | P0 | T-005, T-007 | PENDING | State transition & E2E Scenario A |
| T-009 | Dynamic Pricing Advisor & Reference Data | P1 | T-005 | PENDING | Independent calculation unit tests |
| T-010 | Order Aggregation & Bulk Procurement | P1 | T-008 | PENDING | E2E Scenario B tests |
| T-011 | Logistics, Vehicles & Route Calculation | P1 | T-008, T-010 | PENDING | Capacity & multi-stop tests |
| T-012 | ML Demand Forecasting Pipeline & API | P1 | T-005 | PENDING | Baseline vs model evaluation |
| T-013 | Payment Sandbox & Settlement Workflow | P1 | T-008 | PENDING | Idempotency & E2E Scenario C |
| T-014 | Trust, Ratings & Dispute Resolution | P1 | T-013 | PENDING | E2E Scenario E & audit tests |
| T-015 | Cold Storage & Micro-Credit (Simulated) | P2 | T-004 | PENDING | Reservation & state tests |
| T-016 | Multilingual (`en`/`ta`/`hi`) & Voice Fallback | P2 | T-002 | PENDING | i18n coverage & review UI tests |
| T-017 | ONDC Interoperability Adapter (Milestone) | P3 | T-008 | PENDING | Contract schema validation |
