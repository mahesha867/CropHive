# CropHive — Testing Report

## 1. Automated Test Coverage

| Suite | Command | Scope | Result |
| --- | --- | --- | --- |
| **Backend (`pytest`)** | `backend\.venv\Scripts\pytest.exe -v` | 11 Django apps: Health/OpenAPI, Auth/RBAC, Farmer/FPO isolation, Crops/Marketplace/Images, Quality, Orders, Pricing, Aggregation, Logistics, Forecasting, Payments, Trust/Disputes/Storage/Credit | **21 passed** |
| **ML Pipeline (`pytest`)** | `backend\.venv\Scripts\pytest.exe ml\test_ml.py -v` | Dataset reproducibility, 12-week chronological holdout, baseline MAE comparison, 2–4 week forecast bounds | **1 passed** |
| **Web Frontend (`vitest`)** | `npm test` (in `web/`) | API configuration & TypeScript + Vite production build (`npm run build`) | **1 passed** |

## 2. End-to-End Hackathon Scenarios Verified

- **Scenario A** (`apps/orders/tests.py`): Farmer creates listing → submits → unrelated FPO blocked (`403`) → owning FPO verifies → Buyer places order → duplicate idempotency key deduplicated → oversell rejected (`400`) → invalid transition rejected (`400`) → cancellation restores stock.
- **Scenario B** (`apps/aggregation/tests.py`): Multi-farmer compatible Grade A contribution → incompatible Grade C rejected (`400`) → FPO approves → fulfilled into single bulk `Order` with accurate stock deductions.
- **Scenario C** (`apps/payments/tests.py`): Order placed → simulated payment captured → early settlement before delivery blocked (`400`) → FPO verifies & assigns vehicle → Transporter delivers → settlement succeeds & order becomes `PAYMENT_SETTLED`.
- **Scenario D** (`apps/pricing/tests.py`): Independent MSP-floor check for Paddy + non-MSP Tomato breakdown with explicit `is_simulated=True`, `is_estimated=True`, and calculation explanation.
- **Scenario E** (`apps/trust/tests.py`): Delivery-gated rating → Buyer opens dispute → non-admin resolve blocked (`403`) → Admin resolves dispute → `AuditLog` & `Notification` persisted.
