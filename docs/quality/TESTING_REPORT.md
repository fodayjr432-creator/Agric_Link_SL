# Testing report

**Verification date:** 2026-11-28. No database connection or backend test was made.

| Component/check | Actual result | Evidence |
|---|---|---|
| Django backend suite | Not run in this review | Latest known result is 82 passed from prior work; historical, not reverified. Backend test runner may create/drop PostgreSQL test DB and effective target was not verified. |
| Django system/migration checks | Not run | Current DB target was not verified; no backend runtime setup was attempted. |
| Terminal prototype | 31 passed | Executed 2026-11-28 with `python -m pytest prototype/tests/ -q`; completed in 0.24s. |
| Frontend Vitest | 12 passed in 5 files | Executed 2026-11-28 with installed local Node/npm. |
| Frontend TypeScript | Passed | `npm run typecheck` executed 2026-11-28. |
| Frontend ESLint | Passed | `npm run lint` executed 2026-11-28. |
| Frontend production build | Passed | `npm run build` executed 2026-11-28 using Next.js 16.4.6. |

No new backend pass/fail/skip count is claimed. Frontend checks did not contact Django or PostgreSQL.

## Backend test safety

Before pytest, verify effective settings without printing credentials; confirm PostgreSQL host is isolated development, DB_NAME is not production/intended, TEST_DB_NAME is separate and disposable, and DB permissions are appropriate. The runner may create/drop test DB. Do not use `--reuse-db` without verifying contents. PostgreSQL is required for locking behavior. Never test against intended Supabase production.

## Coverage and gates

Backend tests use pytest-django and app-level test modules. Frontend uses Vitest/jsdom/Testing Library for current policy, cookie/body helpers and shared UI. Prototype tests are separate and in-memory. No browser E2E suite is present/reported. Buyer order-to-delivery-to-confirmation, early-release rejection and cross-user isolation remain release-blocking acceptance coverage once portal screens exist; execute only in an isolated disposable environment.
