# CropHive — Changelog

## v0.1.0 (SIH26033 Hackathon Delivery — 2026-12-10)
- **Phase 0:** Workspace discovery and initial architecture/requirements/roadmap/risk documentation.
- **Phase 1:** Monorepo scaffolding (`backend/`, `web/`, `mobile/`, `ml/`), Docker Compose, OpenAPI, healthcheck, and base test suites.
- **Phase 2:** Custom `User`, JWT auth, RBAC, `FarmerProfile` (consent-gated GPS), `FPO`, `FpoMembership`, `BuyerProfile`, and `AuditLog`.
- **Phase 3:** `CropCategory`, `Crop`, `PriceReference`, `CropListing`, image validation, marketplace search/filter/sort, Haversine distance, `seed_demo_data`, and Web Marketplace/Farmer Listing UI.
- **Phase 4:** 5-point `QualityChecklist`, FPO-scoped `QualityVerification`, `Order` lifecycle state machine, atomic `InventoryReservation`, and Web Orders / FPO Queue UI.
- **Phase 5:** Transparent `PriceRecommendation` engine and `Aggregation` bulk procurement workflow.
- **Phase 6:** `TransporterProfile`, `Vehicle` capacity limits, nearest-neighbor `Shipment` routing (`CALCULATED`/`ESTIMATED`), and `DeliveryConfirmation`.
- **Phase 7:** `ml/` forecasting pipeline (`GradientBoostingRegressor` vs 4-week baseline), `apps.forecasting` API, and Recharts Forecast Dashboard.
- **Phase 8:** `SIMULATED` payments with delivery-gated settlement, transaction-gated `Rating`, admin `Dispute` resolution, `Notification`, `StorageFacility`/`StorageReservation`, `CreditApplication`, `en`/`ta`/`hi` i18n, and voice-draft fallback.
- **Phase 9–10:** OpenAPI schema export (`docs/openapi.yaml`), final documentation suite, and full test verification.
