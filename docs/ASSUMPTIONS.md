# CropHive — Assumptions & Open Decisions

## 1. Environmental & Infrastructure Assumptions

1. **Local Database Fallback:** Because PostgreSQL, PostGIS, and Docker are not installed on the current host machine, local development and automated test runs will use SQLite with a Python Haversine distance utility as a fallback, while maintaining full PostgreSQL + PostGIS compatibility in migrations and `docker-compose.yml`.
2. **External APIs Simulated:** No live credentials exist for Agmarknet, eNAM, IMD Weather, UPI/Razorpay/Cashfree, NBFC/NABARD, or ONDC. All external integrations will be implemented behind clean adapter interfaces in `SIMULATED` / `SANDBOX` mode and explicitly labelled in the UI and API responses.
3. **Node.js Execution:** Node.js is installed under `C:\Users\HP\AppData\Local\pi-node\current`. Running `npm`/`npx` commands on Windows may require running outside the restricted sandbox (`BypassSandbox: true`).

## 2. Domain & Product Assumptions

1. **Standardized Units:** Quantities will be normalized internally (e.g., `kg` and `quintal` with explicit conversion factors) so aggregation and pricing calculations remain consistent.
2. **Quality Checklist:** Since SIH26033 does not prescribe exact crop-by-crop parameters, we will seed a configurable 5-point checklist per category (e.g., Moisture/Freshness, Size/Uniformity, Blemish/Pest Damage, Packaging/Cleanliness, Ripeness/Maturity) scored 1–5 by FPO managers or admins.
3. **Forecasting Dataset:** Unless an authentic historical mandi/order dataset is supplied, the ML pipeline will generate a clearly labelled synthetic seasonal Indian crop dataset (e.g., Tomato, Onion, Potato, Paddy, Wheat across Tamil Nadu, Maharashtra, Punjab) to demonstrate end-to-end training, baseline comparison, and inference.
4. **Voice Input:** Browser Web Speech API / Expo speech fallback will populate draft form fields only; farmers must review and confirm values before submission.

## 3. Unresolved Decisions (For User Confirmation Before Phase 2+)

1. **Target Demo Region Focus:** Should the primary seed dataset emphasize Tamil Nadu (aligning with Tamil + Hindi + English priority) alongside pan-India crops? (Default: Yes, Tamil Nadu + Maharashtra + Punjab).
2. **Mobile Scope:** Should the Expo React Native app prioritize Farmer & Transporter workflows while Web serves Buyers, FPO Managers, and Admins (with responsive mobile web support for all roles)? (Default: Yes).
