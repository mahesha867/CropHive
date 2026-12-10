# CropHive — Requirements & Traceability Matrix

## 1. Functional Requirements (FR)

### Module 1: Farmer & FPO Management
- **FR-1.1:** Farmers can register, maintain profiles (name, contact, village, district, optional consented coordinates, farm size, preferred language), and associate with an FPO.
- **FR-1.2:** FPO managers can manage associated farmers, verify membership, and are restricted from accessing unrelated farmers' private data.
- **FR-1.3:** Accessible onboarding with clear labels, large touch targets, localized text (English, Tamil, Hindi), and text fallback for voice input.

### Module 2: Crop Listing & Catalog
- **FR-2.1:** Farmers can create, edit, and cancel crop listings with crop category, variety, quantity, unit, expected price, harvest/availability dates, location, grade, and images.
- **FR-2.2:** Listing lifecycle enforced: `DRAFT → PENDING_VERIFICATION → ACTIVE → PARTIALLY_SOLD → SOLD / EXPIRED / CANCELLED`.
- **FR-2.3:** Prevent negative quantities, invalid dates, and overselling via database transactions and row-level locking/atomic updates.

### Module 3: Buyer Marketplace
- **FR-3.1:** Buyers (consumers, retailers, HORECA, institutional) can search and filter active listings by crop, location, price, quality grade, quantity, and availability, and sort by relevance, price, or distance.
- **FR-3.2:** Listing detail views display seller info, quality verification evidence, available quantity, and price comparison against reference prices.

### Module 4: Quality Verification & Grading
- **FR-4.1:** Standardized 5-point configurable quality checklist per crop category.
- **FR-4.2:** Authorized FPO managers and admins record verification outcomes (`PENDING`, `VERIFIED`, `REJECTED`, `NEEDS_REVIEW`), grade, remarks, and supporting evidence with an immutable audit trail.
- **FR-4.3:** Uploaded images are stored as human-verifiable evidence, never misrepresented as automated AI CV grading.

### Module 5: Dynamic Pricing Advisor
- **FR-5.1:** Transparent price recommendation engine combining reference mandi price, MSP (only where applicable), crop variety, grade, distance/transport cost, quantity, and operational deductions.
- **FR-5.2:** Output clearly separates reference mandi price, MSP (if applicable), estimated transport cost, operational deductions, recommended farmer floor price, and suggested buyer price range, along with source, timestamp, and calculation explanation.

### Module 6: Order Management
- **FR-6.1:** Full order lifecycle: `CREATED → CONFIRMED → QUALITY_CHECK → AGGREGATION_PENDING → LOGISTICS_ASSIGNED → PICKED_UP → IN_TRANSIT → DELIVERED → PAYMENT_SETTLED`, plus `CANCELLED`, `REJECTED`, `DISPUTED`.
- **FR-6.2:** Server-side price/total calculation, atomic inventory reservation, duplicate-order protection, and complete order event history.

### Module 7: Order Aggregation
- **FR-7.1:** Group compatible farmer listings/orders (matching crop, grade, pickup proximity, delivery destination, and delivery window) into bulk procurement fulfillments without mixing incompatible produce.
- **FR-7.2:** Transparent aggregation records showing participating farmers, individual contributions, combined quantity, buyer requirement, and FPO/admin approval status.

### Module 8: Logistics & Route Optimization
- **FR-8.1:** Transporter profiles, vehicle capacity records, pickup/delivery management, shared truckload planning, and shipment status tracking with delivery confirmation.
- **FR-8.2:** Documented distance/capacity-aware routing algorithm; route status explicitly tagged as `CALCULATED`, `ESTIMATED`, `MANUALLY_ASSIGNED`, or `SIMULATED`.

### Module 9: AI Demand Forecasting
- **FR-9.1:** Time-series forecasting pipeline predicting regional crop demand 2–4 weeks ahead using historical demand/orders, seasonality, weather, and festival features.
- **FR-9.2:** Pipeline includes data validation, baseline comparison, held-out evaluation metrics (MAE/RMSE/MAPE), model versioning, and uncertainty intervals. Synthetic demo datasets are explicitly labelled.

### Module 10: Payment & Escrow Workflow
- **FR-10.1:** Payment initiation, status tracking, transaction references, settlement rules tied to delivery confirmation, refunds, and immutable payment audit logs.
- **FR-10.2:** Sandbox/simulated provider clearly marked `SIMULATED`; zero storage of raw card/UPI PIN/banking credentials.

### Module 11: Micro-Credit
- **FR-11.1:** Farmer credit application workflow (`DRAFT → SUBMITTED → UNDER_REVIEW → APPROVED / REJECTED → DISBURSED`) linked to transaction history, with simulated partner eligibility records.

### Module 12: Cold Storage Network
- **FR-12.1:** Storage partner directory (location, supported produce, total/available capacity, conditions, charges) and farmer storage reservation requests with entry/exit records. Demo facilities clearly labelled.

### Module 13: Trust, Ratings & Disputes
- **FR-13.1:** Transaction-gated ratings (only completed orders) for buyers, sellers, and delivery.
- **FR-13.2:** Dispute creation, status tracking, and admin resolution with audit logs.

### Module 14: Multilingual & Low-Bandwidth Access
- **FR-14.1:** Extensible translation dictionaries for English, Tamil, and Hindi.
- **FR-14.2:** Voice-assisted listing input with mandatory user review/confirmation and text fallback; image compression and paginated APIs.

---

## 2. Non-Functional Requirements (NFR)

- **NFR-1 Security:** Argon2/PBKDF2 password hashing, JWT/session auth, server-side RBAC + object-level permissions, Zod/DRF input validation, rate limiting, safe file upload checks (MIME/size), no secret leakage, audit logging.
- **NFR-2 Data Integrity:** PostgreSQL/PostGIS target schema with foreign keys, check constraints, unique constraints, atomic transactions (`SELECT FOR UPDATE` / conditional updates), and migrations.
- **NFR-3 Performance & Low Bandwidth:** Paginated list endpoints, compressed media, minimal payload sizes, TanStack Query caching.
- **NFR-4 Responsiveness & Accessibility:** Web UI responsive across desktop, tablet, and mobile; explicit loading, empty, error, and confirmation states.
- **NFR-5 Maintainability & Observability:** Modular Django apps, typed TypeScript frontends, structured logging, OpenAPI docs, automated test suites.

---

## 3. Requirements Traceability Matrix (RTM)

| Req ID | Module | Planned Implementation (Backend / Frontend / ML) | Verification Method |
| --- | --- | --- | --- |
| FR-1.1–1.3 | Farmer & FPO | `apps/users`, `apps/farmers`; Mobile & Web onboarding | Unit + API permission tests; onboarding flow test |
| FR-2.1–2.3 | Crop Listing | `apps/crops` (`Crop`, `CropListing`, `ListingImage`); atomic stock checks | Concurrency/oversell tests; validation tests |
| FR-3.1–3.2 | Marketplace | `apps/crops` search/filter/sort APIs; Web Buyer Portal | API filter/sort tests; React component/integration tests |
| FR-4.1–4.3 | Quality | `apps/quality` (`QualityChecklist`, `QualityVerification`, `QualityEvidence`) | FPO-only permission tests; state transition tests |
| FR-5.1–5.2 | Pricing | `apps/pricing` (`PriceReference`, `PriceRecommendation` calculator) | Independent unit tests for floor/buyer price math |
| FR-6.1–6.2 | Orders | `apps/orders` (`Order`, `OrderItem`, `InventoryReservation`, `OrderEvent`) | E2E Scenarios A & C; invalid transition tests |
| FR-7.1–7.2 | Aggregation | `apps/aggregation` (`Aggregation`, `AggregationContribution`) | E2E Scenario B; incompatible crop rejection test |
| FR-8.1–8.2 | Logistics | `apps/logistics` (`Vehicle`, `Shipment`, `ShipmentStop`, `DeliveryConfirmation`) | Capacity constraint & multi-stop route tests |
| FR-9.1–9.2 | ML Forecasting | `ml/` pipeline + `apps/forecasting` API; Web forecast view | Train/test split, baseline beat check, API schema test |
| FR-10.1–10.2 | Payments | `apps/payments` (`Payment`, `PaymentEvent`) sandbox adapter | Idempotency, settlement-after-delivery, refund tests |
| FR-11.1 | Micro-Credit | `apps/credit` (`CreditApplication`) | State transition & role boundary tests |
| FR-12.1 | Cold Storage | `apps/storage` (`StorageFacility`, `StorageReservation`) | Capacity reservation & release tests |
| FR-13.1–13.2 | Trust & Disputes | `apps/trust` (`Rating`, `Dispute`, `AuditLog`) | E2E Scenario E; duplicate/ineligible rating tests |
| FR-14.1–14.2 | i18n & Voice | Shared i18n dictionaries (`en`, `ta`, `hi`); Web/Mobile voice confirm | Dictionary completeness check; form review UI test |
