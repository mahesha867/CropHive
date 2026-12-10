# CropHive — API Documentation

- **Base URL:** `/api/v1/`
- **Interactive Swagger UI:** `/api/docs/`
- **OpenAPI 3 Schema:** `/api/schema/` and exported static spec at [openapi.yaml](file:///c:/CropHive/docs/openapi.yaml)
- **Authentication:** JWT Bearer token (`Authorization: Bearer <access_token>`)

## Endpoint Summary

| Domain | Endpoint Prefix | Key Capabilities |
| --- | --- | --- |
| **Health** | `/api/v1/health/` | Service & database connectivity check |
| **Auth & Users** | `/api/v1/auth/register/`, `/token/`, `/token/refresh/`, `/me/`, `/users/` | Registration (blocks `ADMIN`), JWT auth, admin user/role management |
| **Farmers & FPOs** | `/api/v1/fpos/`, `/farmers/`, `/fpo-memberships/`, `/fpo-memberships/{id}/verify/` | Consent-gated GPS, FPO-scoped farmer visibility & membership verification |
| **Buyers** | `/api/v1/buyers/` | Consumer, Retailer, HORECA, Institutional profiles |
| **Crops & Marketplace** | `/api/v1/crop-categories/`, `/crops/`, `/price-references/`, `/listings/` | Search, filter, sort, Haversine distance, image upload (`<=5MB`), `/submit/`, `/cancel/` |
| **Quality** | `/api/v1/quality-checklists/`, `/quality-verifications/` | 5-point checklist, FPO-scoped verification, `/evidence/` image upload |
| **Orders** | `/api/v1/orders/`, `/orders/{id}/transition/` | Atomic inventory reservation, `idempotency_key`, state machine & `OrderEvent` log |
| **Pricing Advisor** | `/api/v1/pricing/recommend/` | Transparent mandi, MSP, transport, operational deduction & floor/range calculation |
| **Aggregation** | `/api/v1/aggregations/` | `/contribute/`, `/approve/`, `/fulfill/` into bulk `Order` |
| **Logistics** | `/api/v1/transporters/`, `/vehicles/`, `/shipments/` | Capacity-checked assignment, nearest-neighbor routing, `/accept/`, `/update-status/`, `/confirm-delivery/` |
| **Forecasting** | `/api/v1/forecasts/`, `/forecasts/models/`, `/forecasts/refresh/` | 2–4 week demand forecasts & held-out evaluation metrics (synthetic demo data) |
| **Payments** | `/api/v1/payments/`, `/payments/{id}/settle/`, `/refund/` | Simulated sandbox capture, delivery-gated settlement, idempotency |
| **Trust & Disputes** | `/api/v1/ratings/`, `/disputes/`, `/disputes/{id}/resolve/`, `/notifications/` | Delivery-gated ratings, admin dispute resolution, notifications |
| **Storage & Credit** | `/api/v1/storage-facilities/`, `/storage-reservations/`, `/credit-applications/` | Demo cold-storage capacity reservations & simulated micro-credit workflow |
