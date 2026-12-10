# CropHive — Security Notes

1. **Role-Based & Object-Level Access Control:**
   - Public registration (`RegisterSerializer`) restricts roles to `FARMER`, `FPO_MANAGER`, `BUYER`, and `TRANSPORTER`; `ADMIN` cannot be self-assigned.
   - FPO managers are scoped strictly to farmers with `FpoMembership` in their managed FPOs.
   - All privileged actions (admin user edits, FPO verification, quality verification, aggregation approval, payment settlement, dispute resolution) write immutable `AuditLog` entries.
2. **Server-Side Business Integrity:**
   - Order prices, line totals, and total amounts are computed server-side from persisted listing prices.
   - Inventory deductions execute inside `transaction.atomic()` with `select_for_update()` and DB `CheckConstraint`s.
3. **File Upload Validation:**
   - Crop listing images and quality evidence files are validated via Pillow (`JPEG`, `PNG`, `WEBP`) and capped at `5 MB`.
4. **Data Minimization & Location Consent:**
   - Raw card numbers, UPI PINs, and banking passwords are never collected or stored.
   - `FarmerProfile` rejects `latitude`/`longitude` unless `location_consent=True`.
5. **Production Hardening Checklist:**
   - Set `DJANGO_DEBUG=False`, configure a strong `DJANGO_SECRET_KEY`, restrict `DJANGO_ALLOWED_HOSTS` and `CORS_ALLOWED_ORIGINS`, and serve behind HTTPS/TLS.
