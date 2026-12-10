# CropHive — Risk Assessment & Mitigation

| Risk ID | Risk Description | Likelihood | Impact | Mitigation Strategy |
| --- | --- | --- | --- | --- |
| R-01 | **PostgreSQL/PostGIS & Docker absent locally:** Cannot run native PostGIS queries on host without Docker/Postgres installation. | High (Observed) | Medium | Use `DATABASE_URL` with SQLite fallback for local dev/tests; provide `docker-compose.yml` with `postgis/postgis` for containerized runs; keep spatial logic behind a clean service helper. |
| R-02 | **Python 3.14 wheel compatibility:** Newer Python 3.14 may lack prebuilt wheels for heavy ML libraries (e.g., `prophet`). | Medium | Medium | Use `scikit-learn`, `statsmodels`, `pandas`, and `numpy` (pure/standard wheels); verify `pip install` compatibility in Phase 1 before locking `requirements.txt`. |
| R-03 | **Node.js sandbox restriction on Windows:** `pi-node` path returned `Access is denied` inside standard sandbox. | High (Observed) | Low | Run `npm` / `vite` / `expo` build and test commands with explicit user-approved unsandboxed execution when needed. |
| R-04 | **Inventory overselling under concurrent orders:** Simultaneous buyers purchasing the same lot could exceed available quantity. | Medium | High | Enforce `transaction.atomic()` with row-level locking (`select_for_update()`) and DB `CheckConstraint(quantity_available >= 0)`. |
| R-05 | **Scope creep across 14 modules:** Attempting to build all advanced modules shallowly could compromise core marketplace reliability. | Medium | High | Strict phased execution: P0 core lifecycle (Listing → Verification → Order → Logistics → Settlement) must pass E2E tests before P2/P3 modules. |
| R-06 | **Misrepresentation of simulated integrations:** Judges or users mistaking sandbox payments, mandi feeds, or synthetic forecasts for live data. | Low | High | Mandatory `is_simulated` badge, source timestamp, and transparent calculation breakdown in UI and API responses. |
