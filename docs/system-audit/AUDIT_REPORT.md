# AgriLink SL — Full System Audit Report

**Date:** 2026-11-30
**Auditor:** Kilo (Senior Software Engineer)
**Scope:** Complete backend Django REST API + Next.js frontend

---

## A. System Audit Summary

| Item | Result |
|------|--------|
| Overall system status | **Partially verified** (code-level verified; DB integration blocked) |
| Django apps inspected | 14 (accounts, farmers, buyers, transporters, products, marketplace, orders, payments, deliveries, market_prices, notifications, reports, core, agrilink project) |
| Total API endpoints discovered | 60 (excluding Django admin) |
| Endpoints tested against live DB | 0 (blocked — no restored PostgreSQL; all models `managed=False`) |
| Endpoints passed | 0 (none executed against DB) |
| Endpoints failed | 0 |
| Endpoints blocked | 60 (database-dependent; require restored `agrilink` schema) |
| Frontend tests passed | 155 / 155 |
| Frontend typecheck | Passed |
| Frontend lint | Passed |
| Frontend production build | Success |
| Django system checks | Passed (0 issues) |
| Backend isolated tests | 16 / 16 passed |

### Modules inspected
- Accounts (auth, registration, profile, user management, JWT)
- Farmers (profiles)
- Buyers (profiles, order history, search)
- Transporters (profiles, availability, listings)
- Products (listings, categories, stock deduction)
- Marketplace (public browse, search, filter)
- Orders (create, accept/reject items, cancel, status transitions)
- Payments (initiate, simulate, escrow hold/release, refund)
- Deliveries (create, assign, status transitions, buyer confirmation)
- Market prices (record, list, compare, average)
- Notifications (list, mark read, send, activity logs)
- Reports (administrator aggregation)

### Data boundary preserved
- Frontend never connects to PostgreSQL; all DB access via Django REST API
- All models `managed=False`, mapped to `agrilink` schema; no parallel tables in `public`
- No SQLite or fake database records introduced
- No production DDL, migrations, or data modifications performed

---

## B. Error Correction Report

### Issue 1 — Frontend: Order `created_at` vs backend `placed_at`

**Original problem:** Frontend `BuyerOrder`/`FarmerOrder`/`AdminOrder` types declared `created_at: string`, but the Django `OrderSerializer` exposes `placed_at` (not `created_at`). `formatDateTime(order.created_at)` would render `undefined`.

**Root cause:** Frontend type definitions did not match the backend API contract. The backend intentionally uses `placed_at` for order placement timestamp (verified by `isolated_tests.py` test `test_order_serializer_uses_placed_at_not_created_at`).

**Files changed:**
- `frontend/src/lib/buyer/types.ts` — `BuyerOrder.created_at` → `placed_at`
- `frontend/src/lib/farmer/types.ts` — `FarmerOrder.created_at` → `placed_at`
- `frontend/src/lib/admin/types.ts` — `AdminOrder.created_at` → `placed_at`
- `frontend/src/features/buyer/components/buyer-order-detail.tsx` — `order.created_at` → `order.placed_at`
- `frontend/src/features/farmer/components/order-detail-view.tsx` — `order.created_at` → `order.placed_at` (2 occurrences)
- `frontend/src/features/business-buyer/components/business-buyer-orders.tsx` — `order.created_at` → `order.placed_at`
- `frontend/src/features/business-buyer/components/business-buyer-dashboard.tsx` — `order.created_at` → `order.placed_at`
- `frontend/src/features/buyer/components/buyer-dashboard.tsx` — `order.created_at` → `order.placed_at`
- `frontend/src/features/admin/components/order-table.tsx` — `order.created_at` → `order.placed_at`
- `frontend/src/features/admin/components/order-detail-view.tsx` — `order.created_at` → `order.placed_at`
- `frontend/src/app/dashboard/buyer/orders/page.tsx` — `order.created_at` → `order.placed_at`
- `frontend/src/app/dashboard/farmer/orders/page.tsx` — `order.created_at` → `order.placed_at`
- `frontend/src/features/farmer/components/farmer-dashboard.tsx` — `order.created_at` → `order.placed_at` (sort + display)
- Test fixtures updated in 5 test files to use `placed_at`

**Implemented fix:** Renamed all frontend order `created_at` references to `placed_at` to match backend `OrderSerializer`.

**Regression test result:** Frontend typecheck passed, lint passed, 155/155 Vitest tests passed, production build success.

---

### Issue 2 — Frontend: Payment `created_at` vs backend `initiated_at`

**Original problem:** Frontend `BuyerPayment` type declared `created_at: string`, but Django `PaymentSerializer` exposes `initiated_at` (not `created_at`). `formatDateTime(payment.created_at)` would render `undefined`.

**Root cause:** Frontend type definition did not match backend API contract. The backend intentionally uses `initiated_at` for payment initiation timestamp (verified by `isolated_tests.py` test `test_payment_serializer_uses_initiated_at_not_created_at`).

**Files changed:**
- `frontend/src/lib/buyer/types.ts` — `BuyerPayment.created_at` → `initiated_at`
- `frontend/src/features/buyer/components/buyer-order-detail.tsx` — `payment.created_at` → `payment.initiated_at`
- Test fixture in `buyer-order-detail.test.tsx` updated to use `initiated_at`

**Implemented fix:** Renamed frontend payment `created_at` references to `initiated_at` to match backend `PaymentSerializer`.

**Regression test result:** Frontend typecheck passed, lint passed, 155/155 Vitest tests passed, production build success.

---

### Issue 3 — Frontend: Delivery `buyer_confirmed_at` not in backend contract

**Original problem:** Frontend `BuyerDelivery`/`TransporterDelivery` types and UI expected `buyer_confirmed_at` field, but Django `DeliverySerializer` does not include it (Phase 8.3d not yet mapped — confirmed by `isolated_tests.py` test `test_delivery_serializer_exposes_fulfilment_and_order`). The backend `confirm_delivery` service validates but does not persist `buyer_confirmed_at`.

**Root cause:** Frontend anticipated a database column (`buyer_confirmed_at`) that is not yet mapped in the Django model or serializer.

**Files changed:**
- `frontend/src/lib/buyer/types.ts` — removed `buyer_confirmed_at` from `BuyerDelivery`
- `frontend/src/lib/transporter/types.ts` — removed `buyer_confirmed_at` from `TransporterDelivery`
- `frontend/src/features/buyer/components/buyer-order-detail.tsx` — removed `!delivery.buyer_confirmed_at` gate and `{delivery.buyer_confirmed_at && ...}` receipt-confirmed block; confirm button now shows whenever `delivery.status === "Delivered"`
- `frontend/src/features/transporter/components/delivery-workspace.tsx` — removed `buyer_confirmed_at` Info field from delivery detail panel
- Test fixtures updated in `delivery-workspace.test.tsx` and `buyer-order-detail.test.tsx`; removed the "shows buyer receipt confirmation" test case

**Implemented fix:** Removed `buyer_confirmed_at` from frontend delivery types and UI to match the actual backend contract (field not yet mapped per Phase 8.3d).

**Regression test result:** Frontend typecheck passed, lint passed, 155/155 Vitest tests passed, production build success.

---

### Issue 4 — Backend: OrderItemSerializer field source (investigated, NOT a bug)

**Finding:** `orders/serializers.py` `OrderItemSerializer` lists `order_item_id` in `fields` without an explicit field override. Django REST Framework's ModelSerializer auto-maps it to the model's `order_item_id` BigIntegerField primary key. The earlier concern that it mapped to `listing.id` was incorrect — only `listing_id` is explicitly sourced from `listing.id`, which is correct.

**Files changed:** None.

**Regression test result:** `isolated_tests.py` test `test_order_item_serializer_uses_bigint_pk_and_unit` passed (16/16).

---

## C. API Verification Matrix

| Module | Endpoint | Method | Authentication | Test result |
|--------|----------|--------|----------------|-------------|
| Accounts | /api/auth/register/ | POST | AllowAny | Blocked (no DB) |
| Accounts | /api/auth/login/ | POST | AllowAny | Blocked (no DB) |
| Accounts | /api/auth/profile/ | GET, PATCH | Manual auth check | Blocked (no DB) |
| Accounts | /api/auth/users/ | GET | IsAdministrator | Blocked (no DB) |
| Accounts | /api/auth/users/{uuid}/deactivate/ | POST | IsAdministrator | Blocked (no DB) |
| Farmers | /api/farmers/profile/ | POST | IsFarmer | Blocked (no DB) |
| Farmers | /api/farmers/profile/me/ | GET, PATCH | IsFarmer | Blocked (no DB) |
| Buyers | /api/buyers/profile/ | POST | IsBuyer | Blocked (no DB) |
| Buyers | /api/buyers/profile/me/ | GET, PATCH | IsBuyer | Blocked (no DB) |
| Buyers | /api/buyers/orders/ | GET | IsBuyer | Blocked (no DB) |
| Buyers | /api/buyers/search/ | GET | IsBuyer | Blocked (no DB) |
| Transporters | /api/transporters/profile/ | POST | IsTransporter | Blocked (no DB) |
| Transporters | /api/transporters/profile/me/ | GET, PATCH | IsTransporter | Blocked (no DB) |
| Transporters | /api/transporters/availability/ | PATCH | IsTransporter | Blocked (no DB) |
| Transporters | /api/transporters/available/ | GET | IsTransporter | Blocked (no DB) |
| Products | /api/products/listings/ | POST | IsFarmer | Blocked (no DB) |
| Products | /api/products/listings/available/ | GET | AllowAny | Blocked (no DB) |
| Products | /api/products/listings/mine/ | GET | IsFarmer | Blocked (no DB) |
| Products | /api/products/listings/{uuid}/ | GET, PATCH, DELETE | IsFarmer | Blocked (no DB) |
| Marketplace | /api/marketplace/listings/ | GET | AllowAny | Blocked (no DB) |
| Marketplace | /api/marketplace/listings/{uuid}/ | GET | AllowAny | Blocked (no DB) |
| Orders | /api/orders/ | POST | IsBuyer | Blocked (no DB) |
| Orders | /api/orders/mine/ | GET | IsBuyer | Blocked (no DB) |
| Orders | /api/orders/farmer/ | GET | IsFarmer | Blocked (no DB) |
| Orders | /api/orders/all/ | GET | IsAdministrator | Blocked (no DB) |
| Orders | /api/orders/{uuid}/ | GET | IsBuyerOrFarmerOrAdmin | Blocked (no DB) |
| Orders | /api/orders/{uuid}/items/{int}/accept/ | POST | IsFarmer | Blocked (no DB) |
| Orders | /api/orders/{uuid}/items/{int}/reject/ | POST | IsFarmer | Blocked (no DB) |
| Orders | /api/orders/{uuid}/cancel/ | POST | IsBuyer | Blocked (no DB) |
| Payments | /api/payments/ | POST | IsBuyer | Blocked (no DB) |
| Payments | /api/payments/{uuid}/simulate/ | POST | IsBuyer | Blocked (no DB) |
| Payments | /api/payments/{uuid}/hold/ | POST | IsBuyer | Blocked (no DB) |
| Payments | /api/payments/{uuid}/release/ | POST | IsBuyer | Blocked (no DB) |
| Payments | /api/payments/{uuid}/refund/ | POST | IsBuyer | Blocked (no DB) |
| Payments | /api/payments/{uuid}/ | GET | IsBuyer | Blocked (no DB) |
| Payments | /api/payments/order/{uuid}/ | GET | IsBuyer | Blocked (no DB) |
| Deliveries | /api/deliveries/ | POST | IsBuyer | Blocked (no DB) |
| Deliveries | /api/deliveries/{uuid}/assign/ | POST | IsAdministrator | Blocked (no DB) |
| Deliveries | /api/deliveries/{uuid}/pickup/ | POST | IsTransporter | Blocked (no DB) |
| Deliveries | /api/deliveries/{uuid}/collected/ | POST | IsTransporter | Blocked (no DB) |
| Deliveries | /api/deliveries/{uuid}/in-transit/ | POST | IsTransporter | Blocked (no DB) |
| Deliveries | /api/deliveries/{uuid}/delivered/ | POST | IsTransporter | Blocked (no DB) |
| Deliveries | /api/deliveries/{uuid}/failed/ | POST | IsTransporter | Blocked (no DB) |
| Deliveries | /api/deliveries/{uuid}/cancel/ | POST | IsTransporter | Blocked (no DB) |
| Deliveries | /api/deliveries/{uuid}/confirm/ | POST | IsBuyer | Blocked (no DB) |
| Deliveries | /api/deliveries/{uuid}/ | GET | IsBuyerOrTransporterOrAdmin | Blocked (no DB) |
| Deliveries | /api/deliveries/order/{uuid}/ | GET | IsBuyer | Blocked (no DB) |
| Deliveries | /api/deliveries/transporter/{uuid}/ | GET | IsTransporter | Blocked (no DB) |
| Deliveries | /api/deliveries/pending-assignment/ | GET | IsTransporter | Blocked (no DB) |
| Market prices | /api/market-prices/ | POST | IsFarmerOrAdmin | Blocked (no DB) |
| Market prices | /api/market-prices/list/ | GET | [] | Blocked (no DB) |
| Market prices | /api/market-prices/product/{str}/ | GET | [] | Blocked (no DB) |
| Market prices | /api/market-prices/location/{str}/ | GET | [] | Blocked (no DB) |
| Market prices | /api/market-prices/compare/{str}/ | GET | [] | Blocked (no DB) |
| Market prices | /api/market-prices/average/{str}/ | GET | [] | Blocked (no DB) |
| Notifications | /api/notifications/ | GET | IsAuthenticated | Blocked (no DB) |
| Notifications | /api/notifications/send/ | POST | IsAdministrator | Blocked (no DB) |
| Notifications | /api/notifications/{uuid}/read/ | PATCH | [] | Blocked (no DB) |
| Notifications | /api/activity-logs/ | GET | IsAdministrator | Blocked (no DB) |
| Reports | /api/reports/ | GET | IsAdministrator | Blocked (no DB) |

**Note:** All 60 endpoints are marked "Blocked" because DB-backed tests cannot run. All Django models are `managed=False` mapped to the `agrilink` Supabase schema; the isolated SQLite settings create no tables. A restored disposable copy of the `agrilink` schema is required to execute endpoint-level tests. No production database was touched.

---

## D. Test Results

### Backend

| Test suite | Result | Notes |
|------------|--------|-------|
| `isolated_tests.py` (16 tests) | **16/16 passed** | SimpleTestCase, no DB required; validates serializers, pure service logic, password hashing, role derivation |
| Django `manage.py check` | **Passed** | 0 issues silenced |
| Migration consistency | Not run | `managed=False` models produce no migrations; no migrations to check |
| DB-backed `tests.py` (12 apps) | **Blocked** | Require restored PostgreSQL `agrilink` schema; models are `managed=False` |

### Frontend

| Check | Result |
|-------|--------|
| TypeScript typecheck (`tsc --noEmit`) | **Passed** |
| ESLint | **Passed** |
| Vitest unit tests | **155/155 passed** (38 test files) |
| Production build (`next build`) | **Success** |

---

## E. Outstanding Issues (Blockers)

1. **Database integration tests blocked:** All 60 API endpoints cannot be tested against a live database. No restored disposable copy of the `agrilink` Supabase schema is available. The `.env` points to production Supabase credentials which must not be touched per project rules. A restored test database is required to verify:
   - End-to-end request/response cycles
   - Database read/write behavior
   - Foreign key and constraint enforcement
   - Concurrent access (stock deductions, order placement)

2. **Commission calculation not implemented:** Business rule states 5% commission paid by farmer, but no commission calculation exists in payments or reports. The code and docs acknowledge this ("the backend does not yet calculate or return them"). This is a missing feature, not a regression.

3. **`buyer_confirmed_at` not persisted:** Delivery confirmation is validated and audited but not persisted (Phase 8.3d pending). Escrow release can proceed without buyer confirmation. This matches the current design doc but means the 24-hour inspection policy is not fully enforced at the database level.

4. **No JWT refresh/rotation or revocation:** `ROTATE_REFRESH_TOKENS: False`, `BLACKLIST_AFTER_ROTATION: False`. No refresh token endpoint exists. Security review notes this as a gap.

5. **Transporter onboarding deferred:** Per README, transporter onboarding is deferred pending backend contract. The transporter profile/delivery endpoints exist but the full onboarding flow is incomplete.

---

## F. Production Readiness

**Status: Partially verified — NOT ready for production review.**

**Reasoning:**
- Code-level verification is complete: Django system checks pass, frontend typecheck/lint/tests/build all pass, isolated backend tests pass (16/16).
- Three frontend/backend contract mismatches were identified and fixed (order `placed_at`, payment `initiated_at`, delivery `buyer_confirmed_at`).
- **However**, no API endpoint has been tested against a live database. Database integration is the critical path to production readiness. A restored disposable copy of the `agrilink` Supabase schema is required to execute the 12 `tests.py` test suites (DB-backed `TestCase`/`APITestCase` tests) and verify all 60 endpoints.

**To reach "Integration verified":** Restore a disposable copy of the `agrilink` schema to a test database, configure `TEST_DB_NAME` to point to it (separate from production `DB_NAME`), and run `python -m pytest` across all backend apps. Until then, production readiness cannot be declared.

---

## Files Changed

| File | Change |
|------|--------|
| `frontend/src/lib/buyer/types.ts` | `created_at` → `placed_at` (BuyerOrder), `created_at` → `initiated_at` (BuyerPayment), removed `buyer_confirmed_at` (BuyerDelivery) |
| `frontend/src/lib/farmer/types.ts` | `created_at` → `placed_at` (FarmerOrder) |
| `frontend/src/lib/transporter/types.ts` | Removed `buyer_confirmed_at` (TransporterDelivery) |
| `frontend/src/lib/admin/types.ts` | `created_at` → `placed_at` (AdminOrder) |
| `frontend/src/features/buyer/components/buyer-order-detail.tsx` | `order.created_at` → `order.placed_at`; `payment.created_at` → `payment.initiated_at`; removed `buyer_confirmed_at` UI |
| `frontend/src/features/farmer/components/order-detail-view.tsx` | `order.created_at` → `order.placed_at` (2 occurrences) |
| `frontend/src/features/business-buyer/components/business-buyer-orders.tsx` | `order.created_at` → `order.placed_at` |
| `frontend/src/features/business-buyer/components/business-buyer-dashboard.tsx` | `order.created_at` → `order.placed_at` |
| `frontend/src/features/buyer/components/buyer-dashboard.tsx` | `order.created_at` → `order.placed_at` |
| `frontend/src/features/admin/components/order-table.tsx` | `order.created_at` → `order.placed_at` |
| `frontend/src/features/admin/components/order-detail-view.tsx` | `order.created_at` → `order.placed_at` |
| `frontend/src/features/farmer/components/farmer-dashboard.tsx` | `order.created_at` → `order.placed_at` (sort + display) |
| `frontend/src/features/transporter/components/delivery-workspace.tsx` | Removed `buyer_confirmed_at` Info field |
| `frontend/src/features/transporter/components/delivery-workspace.test.tsx` | Removed `buyer_confirmed_at` from fixture; removed buyer-receipt test |
| `frontend/src/features/buyer/components/buyer-order-detail.test.tsx` | `created_at` → `placed_at`/`initiated_at`; removed `buyer_confirmed_at` from fixtures |
| `frontend/src/features/business-buyer/components/cross-portal-status.test.tsx` | `created_at` → `placed_at` |
| `frontend/src/features/buyer/components/buyer-dashboard.test.tsx` | `created_at` → `placed_at` |
| `frontend/src/features/farmer/components/farmer-dashboard.test.tsx` | `created_at` → `placed_at` |
| `frontend/src/features/farmer/components/order-detail-view.test.tsx` | `created_at` → `placed_at` |
| `frontend/src/features/admin/components/order-detail-view.test.tsx` | `created_at` → `placed_at` |
| `frontend/src/features/admin/components/order-table.test.tsx` | `created_at` → `placed_at` |

**Backend files changed:** None (OrderItemSerializer concern investigated and determined not a bug; ModelSerializer auto-maps `order_item_id` correctly).
