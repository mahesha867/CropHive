# CropHive — Known Limitations

1. **Simulated External Integrations:** Agmarknet mandi feeds, MSP reference records, payment capture/settlement, NBFC/NABARD micro-credit workflows, and cold-storage partner facilities are implemented as `SIMULATED` / demonstration adapters because live provider credentials are unavailable.
2. **Synthetic ML Demand Dataset:** `ml/train_and_evaluate.py` trains on a clearly labelled synthetic seasonal dataset (`780` rows) until authentic multi-year historical order/mandi datasets are connected.
3. **Local Database Fallback:** Local execution defaults to SQLite with a Python Haversine distance utility because PostgreSQL/PostGIS and Docker are not installed on the current host; `docker-compose.yml` provides the full `postgis/postgis:16-3.4` + `redis:7-alpine` stack.
4. **Mobile App (`mobile/`):** Expo React Native scaffold (`app/_layout.tsx`, `app/index.tsx`) is created and wired to `/api/v1/health/`, while `npm install` and device/emulator testing were not executed in this environment.
5. **ONDC Interoperability:** Scoped as a future `P3` milestone (`T-017`) and not yet implemented.
