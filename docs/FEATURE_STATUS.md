# CropHive — Feature Status Register

Status definitions:
- **IMPLEMENTED:** Genuinely functional, connected to backend/DB, and tested.
- **PARTIALLY IMPLEMENTED:** Core structure exists; incomplete integration or edge cases.
- **SIMULATED:** Demonstration adapter; not connected to a live external provider.
- **PLANNED:** Scoped for upcoming phase; not yet implemented.
- **BLOCKED:** Depends on unavailable external credentials, hardware, or runtime.

| Module / Feature | Status | Notes |
| --- | --- | --- |
| Phase 0 Discovery & Documentation | IMPLEMENTED | Completed in `docs/` |
| User Auth & RBAC (`users`) | IMPLEMENTED | Phase 2: Custom User, JWT, RBAC & admin audit logs tested |
| Farmer & FPO Management (`farmers`) | IMPLEMENTED | Phase 2: FPO, FarmerProfile, consent-gated GPS & scoped FPO verification tested |
| Buyer Management (`buyers`) | IMPLEMENTED | Phase 2: BuyerProfile CRUD & role scoping tested |
| Crop Catalog & Listings (`crops`) | IMPLEMENTED | Phase 3: Categories, Crops, Listings, image upload validation, PriceReference |
| Buyer Marketplace Search & Filters | IMPLEMENTED | Phase 3: Search, district/grade/price filters, Haversine distance & Web UI |
| Quality Verification & 5-Point Checklist (`quality`) | IMPLEMENTED | Phase 4: Configurable 5-point checklist, FPO-scoped verification, evidence & audit log |
| Order Lifecycle & Inventory Reservation (`orders`) | IMPLEMENTED | Phase 4: Atomic reservation, idempotency, state machine, E2E Scenario A tested |
| Dynamic Pricing Advisor (`pricing`) | IMPLEMENTED | Phase 5: Transparent breakdown, MSP floor logic, simulated mandi source tags |
| Order Aggregation (`aggregation`) | IMPLEMENTED | Phase 5: Compatibility rules, FPO approval, bulk Order fulfillment (Scenario B) |
| Logistics & Route Optimization (`logistics`) | IMPLEMENTED | Phase 6: Vehicle capacity limits, nearest-neighbor routing (`CALCULATED`/`ESTIMATED`), delivery confirmation |
| AI Demand Forecasting (`forecasting` + `ml/`) | SIMULATED | Phase 7: Trained GBR pipeline evaluated on held-out 12-week synthetic demo dataset (`MAE 713.74` vs baseline `1399.96`); Recharts UI |
| Payment & Escrow Sandbox (`payments`) | IMPLEMENTED | Phase 8: `SIMULATED` payment capture, delivery-gated settlement, refunds & events |
| Micro-Credit Workflow (`credit`) | IMPLEMENTED | Phase 8: `SIMULATED` NABARD/NBFC workflow (`DRAFT -> SUBMITTED`) |
| Cold Storage Network (`storage`) | IMPLEMENTED | Phase 8: Demo partner facilities & atomic capacity reservations |
| Trust, Ratings & Disputes (`trust`) | IMPLEMENTED | Phase 8: Delivery-gated ratings, admin dispute resolution, AuditLog & notifications |
| Multilingual (`en`, `ta`, `hi`) & Voice Fallback | IMPLEMENTED | Phase 8: `en`/`ta`/`hi` dictionaries + voice draft with review & text fallback |
| ONDC Interoperability Adapter | PLANNED | Phase 8+ Milestone (`SIMULATED`) |
