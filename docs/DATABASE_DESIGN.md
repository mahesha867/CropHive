# CropHive — Database Design & Schema Documentation

## 1. Entity-Relationship Diagram (Core & Identity + Marketplace Lifecycle)

```mermaid
erDiagram
    User ||--o| FarmerProfile : "has (role=FARMER)"
    User ||--o| BuyerProfile : "has (role=BUYER)"
    User ||--o{ FPO : "manages (role=FPO_MANAGER)"
    User ||--o{ AuditLog : "actor"

    FarmerProfile ||--o{ FpoMembership : "joins"
    FPO ||--o{ FpoMembership : "verifies"

    FarmerProfile ||--o{ CropListing : "lists"
    CropCategory ||--o{ Crop : "categorizes"
    Crop ||--o{ CropListing : "referenced by"
    CropListing ||--o{ ListingImage : "has"
    CropListing ||--o{ QualityVerification : "verified via"

    BuyerProfile ||--o{ Order : "places"
    CropListing ||--o{ OrderItem : "fulfills"
    Order ||--o{ OrderItem : "contains"
    Order ||--o{ InventoryReservation : "reserves"
    Order ||--o{ OrderEvent : "logs"
    Order ||--o{ Payment : "settled via"
    Order ||--o{ Rating : "rated in"
    Order ||--o{ Dispute : "disputed in"

    Aggregation ||--o{ AggregationContribution : "combines"
    CropListing ||--o{ AggregationContribution : "contributes"
    Shipment ||--o{ ShipmentStop : "stops at"
    Order ||--o{ ShipmentStop : "delivers"
```

## 2. Implemented Tables (Phase 2)

| Table | App | Key Columns & Constraints |
| --- | --- | --- |
| `users_user` | `users` | `id` (PK), `username` (UNIQUE), `phone` (UNIQUE, nullable), `role` (`FARMER`/`FPO_MANAGER`/`BUYER`/`TRANSPORTER`/`ADMIN`, indexed), `preferred_language` (`en`/`ta`/`hi`), `is_verified` |
| `farmers_fpo` | `farmers` | `id` (PK), `name`, `registration_number` (UNIQUE), `manager_id` (FK `users_user` PROTECT), `district`, `state`, `is_verified` |
| `farmers_farmerprofile` | `farmers` | `id` (PK), `user_id` (1:1 CASCADE), `village`, `district`, `state`, `farm_size_acres` (`Check >= 0`), `location_consent`, `latitude`, `longitude`, `verification_status` |
| `farmers_fpomembership` | `farmers` | `id` (PK), `farmer_id` (FK CASCADE), `fpo_id` (FK CASCADE), `status`, `verified_by_id` (FK SET_NULL), `UniqueConstraint(farmer, fpo)` |
| `buyers_buyerprofile` | `buyers` | `id` (PK), `user_id` (1:1 CASCADE), `buyer_type` (`CONSUMER`/`RETAILER`/`HORECA`/`INSTITUTIONAL`), `organization_name`, `gstin`, `district`, `state`, `delivery_address` |
| `core_auditlog` | `core` | `id` (PK), `actor_id` (FK SET_NULL), `action`, `target_model`, `target_id`, `details` (JSON), `created_at` |

## 3. Data Integrity & Retention Policies

- **Financial & Inventory Safeguards:** `Order`, `InventoryReservation`, and `CropListing` updates will execute inside `transaction.atomic()` with `select_for_update()` and `CheckConstraint`s preventing negative stock.
- **Location Privacy:** `FarmerProfile.latitude` and `longitude` are rejected at serialization if `location_consent` is `False`.
- **Audit Trail:** `AuditLog` records role changes, FPO verifications, quality decisions, and dispute resolutions without cascading deletes (`SET_NULL` on actor).
