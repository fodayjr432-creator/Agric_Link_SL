# AgriLink SL — Phase 9: Database Schema Reconciliation & Architecture Design

**Status:** READ-ONLY design document — awaiting explicit approval before any implementation.
**Role:** Senior Software Engineer / Django Database Architect / PostgreSQL DBA
**Database:** PostgreSQL 17.12 (Supabase Session Pooler, connection verified)
**Target schema:** `agrilink` (25 base tables, plus views, triggers, functions)
**Constraint:** No database objects, application code, or records were modified during this phase.

---

## 1. Executive Summary

The live Supabase PostgreSQL database (`agrilink` schema) does NOT match the Django application's model expectations. The mismatch is structural (table names, column names, primary-key types, split order/fulfilment model) and extends to authentication (Django `AbstractUser` expects `password`, `is_superuser`, `is_staff`, `groups`, `user_permissions`; the DB has `password_hash`, `role_id`, and none of the Django auth tables).

**Recommended approach:** Option A — Existing Schema Mapping via `Meta.db_table` / `db_column` with `managed=False`, combined with a custom authentication backend and a Django `search_path` pointing at the `agrilink` schema. Options B and C were evaluated and rejected for Phase 9 because they either require large model rewrites (B) or risky DDL against a populated DB with live triggers, stored procedures, and views (C).

**No changes are proposed for execution at this time.** This document is the design for approval.

---

## 2. Methodology & Read-Only Constraints

- Connected read-only to the Supabase Session Pooler (`postgres` database, `postgres.fgcnyiunefwckjlaqnae` role, SSL `require`) using `psycopg2`.
- Queried only `information_schema` and `pg_catalog`; ran `SELECT COUNT(*)` row counts.
- Executed zero DDL/DML. No tables, columns, constraints, indexes, views, triggers, functions, or records were created, altered, or dropped.
- No Python application files were modified.
- Temporary inspection scripts were created locally and deleted after use; nothing was committed.

## 3. Live Schema Inventory (from the database)

### 3.1 Schemas
`agrilink`, `public` (empty), plus Supabase system schemas (`auth`, `extensions`, `realtime`, `storage`, `vault`, `pgbouncer`, `graphql_public`). Django will use the `agrilink` schema for its domain tables.

### 3.2 `agrilink` base tables (23)

| # | Table | PK | FK count | Row count | Notes |
|---|-------|----|----------|-----------|-------|
| 1 | activity_logs | activity_log_id (bigint) | 1 (→users.user_id) | 0 | Audit trail |
| 2 | audit_logs | audit_log_id (bigint) | 1 (→users.user_id) | 0 | Audit trail |
| 3 | buyer_profiles | buyer_id (uuid) | 1 (→users.user_id) | 0 | 1:1 with users |
| 4 | deliveries | delivery_id (uuid) | 2 | 0 | → order_fulfilments, transporter_profiles |
| 5 | delivery_status_history | history_id (bigint) | 2 | 0 | → deliveries, users |
| 6 | escrow_transactions | escrow_transaction_id (uuid) | 3 | 0 | → order_fulfilments, payments, users |
| 7 | farmer_profiles | farmer_id (uuid) | 1 (→users.user_id) | 0 | 1:1 with users |
| 8 | fulfilment_status_history | history_id (bigint) | 2 | 0 | → order_fulfilments, users |
| 9 | listing_images | image_id (bigint) | 1 (→product_listings.listing_id) | 0 | |
| 10 | market_prices | market_price_id (bigint) | 1 (→users.user_id) | 0 | |
| 11 | notifications | notification_id (uuid) | 1 (→users.user_id) | 0 | |
| 12 | order_fulfilments | fulfilment_id (uuid) | 2 | 0 | → orders.order_id, farmer_profiles.farmer_id |
| 13 | order_items | order_item_id (bigint) | 9 | 0 | → orders, order_fulfilments, product_listings, farmer_profiles (+) |
| 14 | order_status_history | history_id (bigint) | 2 | 0 | → orders, users |
| 15 | orders | order_id (uuid) | 2 | 0 | → buyer_profiles.buyer_id, user_addresses.address_id |
| 16 | payment_allocations | allocation_id (uuid) | 2 | 0 | → order_fulfilments, payments |
| 17 | payments | payment_id (uuid) | 1 (→orders.order_id) | 0 | |
| 18 | product_categories | category_id (smallint) | 0 | 12 | Reference data (seeded) |
| 19 | product_listings | listing_id (uuid) | 2 | 0 | → farmer_profiles.farmer_id, product_categories.category_id |
| 20 | roles | role_id (smallint) | 0 | 4 | Reference data (seeded) |
| 21 | transporter_profiles | transporter_id (uuid) | 1 (→users.user_id) | 0 | 1:1 with users |
| 22 | user_addresses | address_id (bigint) | 1 (→users.user_id) | 0 | |
| 23 | users | user_id (uuid) | 1 (→roles.role_id) | 0 | Central account table |

> Note: All transactional tables contain **0 rows**; only reference tables are seeded (`roles`=4 rows, `product_categories`=12 rows). Data-loss risk from structural reconciliation is therefore low, but the design still assumes data must be preserved.

### 3.3 `agrilink.users` — central account table (critical)

| Column | Type | Null | Default | Notes |
|---|----|------|---------|-------|
| user_id | uuid | NO | gen_random_uuid() | PK |
| role_id | smallint | NO | — | FK → roles.role_id (RESTRICT) |
| username | varchar(80) | NO | — | unique |
| email | varchar(254) | NO | — | unique |
| password_hash | text | NO | — | NOT `password` |
| phone | varchar(25) | NO | — | unique |
| full_name | varchar(160) | NO | — | |
| district | varchar(100) | NO | — | |
| is_active | boolean | NO | true | |
| last_login_at | timestamptz | YES | — | |
| created_at | timestamptz | NO | CURRENT_TIMESTAMP | |
| updated_at | timestamptz | NO | CURRENT_TIMESTAMP | |

Constraints: unique(email), unique(phone), unique(username); CHECK non-empty username/full_name/district. FK role_id→roles.role_id.

`roles` table contents: 1=FARMER, 2=BUYER, 3=TRANSPORTER, 4=ADMINISTRATOR (role_id smallint PK, role_code/role_name text).

> The `password_hash` column could not be inspected for format because the `users` table has 0 rows. Hash-format verification is listed as a required pre-implementation step (see Authentication Reconciliation, section 7).

### 3.4 Key structural divergences from Django models

| Area | Django expects | Live DB has |
|---|---|---|
| User PK column | `id` (uuid) | `user_id` (uuid) |
| User password column | `password` (varchar 128) | `password_hash` (text) |
| User role | `role` (varchar 20 column) | `role_id` (smallint FK → roles) |
| User auth tables | `auth_user`, `auth_group`, `auth_user_groups`, `auth_user_permissions` | **absent** (only `agrilink.roles`) |
| User table name | `accounts_user` | `agrilink.users` |
| Order table | `orders_order` | `agrilink.orders` (header) **+** `agrilink.order_fulfilments` (fulfilment layer) |
| OrderItem PK | `id` (uuid) | `order_item_id` (bigint) |
| OrderItem table | `orders_orderitem` | `agrilink.order_items` |
| OrderItem unit | absent | `unit` (varchar 30) present |
| OrderItem line_total | computed property | `line_total` (numeric, nullable) column |
| Delivery links to | `orders.Order` | `deliveries.fulfilment_id → order_fulfilments` (NOT `orders`) |
| ActivityLog table | `notifications_activitylog` | `agrilink.activity_logs` |

### 3.5 Views, triggers, functions (must be preserved)

- **Views:** `agrilink.v_active_listings_market`, `agrilink.v_order_fulfilment_summary` (read-only).
- **Agrilink triggers (13):** `trg_*_updated_at` on buyer_profiles, deliveries, farmer_profiles, notifications, product_listings, transporter_profiles, users; `trg_orders_status_history`, `trg_order_fulfilments_status_history`, `trg_order_items_recalc_totals`, plus `set_updated_at` trigger function.
- **Agrilink stored procedures/functions:** `agrilink.set_updated_at` (trigger), `agrilink.sp_create_order_atomic`, `agrilink.sp_cancel_order_and_restock`, `agrilink.sp_release_fulfilment_escrow`, and trigger logging/recalc functions.
- These objects reference `agrilink.*` table/column names. Any rename would break them.

## 4. Database-to-Model Mapping Matrix (Deliverable 1)

Proposed mapping using `Meta.db_table` + `db_column`, `managed=False`. Table access relies on `search_path=agrilink,public` (see section 8).

| Django model | Django db_table | DB table | Mapping notes |
|---|---|---|---|
| accounts.User | accounts_user | agrilink.users | db_table='users'; db_column: id→user_id, password→password_hash |
| accounts.User.role | role | roles.role_id (FK) | No direct text column; resolve via roles lookup (custom property) |
| farmers.FarmerProfile | farmers_farmerprofile | agrilink.farmer_profiles | db_table='farmer_profiles'; user FK→user_id |
| buyers.BuyerProfile | buyers_buyerprofile | agrilink.buyer_profiles | db_table='buyer_profiles'; user FK→user_id (PK==FK, 1:1) |
| transporters.TransporterProfile | transporters_transporterprofile | agrilink.transporter_profiles | db_table='transporter_profiles'; user FK→user_id |
| products.ProductListing | products_productlisting | agrilink.product_listings | db_table='product_listings'; farmer FK→farmer_id, category FK→category_id |
| orders.Order | orders_order | agrilink.orders | Map Order to the `orders` header table; buyer FK→buyer_id |
| orders.OrderFulfilment (new) | — | agrilink.order_fulfilments | No Django model currently; add to model split |
| orders.OrderItem | orders_orderitem | agrilink.order_items | db_table='order_items'; order_item_id bigint PK; extra unit/line_total cols |
| payments.Payment | payments_payment | agrilink.payments | db_table='payments'; order FK→orders.order_id |
| deliveries.Delivery | deliveries_delivery | agrilink.deliveries | db_table='deliveries'; order FK→order_fulfilments.fulfilment_id (NOT orders) |
| market_prices.MarketPrice | market_prices_marketprice | agrilink.market_prices | db_table='market_prices' |
| notifications.Notification | notifications_notification | agrilink.notifications | db_table='notifications' |
| notifications.ActivityLog | notifications_activitylog | agrilink.activity_logs | db_table='activity_logs'; name mismatch |

**DB tables with no Django model:** order_status_history, delivery_status_history, fulfilment_status_history, escrow_transactions, payment_allocations, listing_images, user_addresses, product_categories, roles, audit_logs. These remain managed by the DB/stored procedures; Django maps them read-only or not at all.

## 5. Missing & Incompatible Column Report (Deliverable 2)

### 5.1 Columns Django needs that do NOT exist in the DB

| Django model/field | Expected column | DB equivalent | Resolution |
|---|---|---|---|
| User.password | `password` | `password_hash` | db_column='password_hash' |
| User.is_superuser | `is_superuser` | absent | Derive from role=='administrator' |
| User.is_staff | `is_staff` | absent | Derive from role |
| User.first_name | `first_name` | absent | Map to full_name or leave blank |
| User.last_name | `last_name` | absent | Map to full_name or leave blank |
| User.date_joined | `date_joined` | `created_at` | db_column='created_at' (expose as property) |
| User.last_login | `last_login` | `last_login_at` | db_column='last_login_at' |
| auth groups/permissions M2M | auth_user_groups, auth_user_permissions | absent | Custom permission model (no M2M tables) |
| OrderItem.id | `id` uuid | `order_item_id` bigint | db_column, primary_key=True, BigIntegerField |
| Delivery.order | orders.order_id | order_fulfilments.fulfilment_id | Remodel Delivery to link to fulfilment |

### 5.2 Columns in DB with no Django model equivalent

| DB table.column | Type | Notes |
|---|---|---|
| users.role_id | smallint FK | Drives Django `role` via roles lookup |
| orders.currency_code | bpchar(3) default 'SLE' | Not in Django Order |
| orders.delivery_address_id | bigint FK → user_addresses | Not in Django Order |
| orders.buyer_notes | text | Not in Django Order |
| orders.placed_at/completed_at/cancelled_at | timestamptz | Not in Django Order |
| order_items.unit | varchar(30) | Not in Django OrderItem |
| order_items.line_total | numeric | Computed in Django, stored in DB |
| order_items.order_item_id | bigint PK | Django uses uuid id |
| deliveries.fulfilment_id | uuid FK | Django Delivery links to Order |
| product_categories.* | reference | No Django model |
| roles.* | reference | No Django model |

## 6. Primary-Key & Foreign-Key Compatibility Report (Deliverable 3)

| Django model | Django PK type | DB PK type | Match? | DB FK targets | Django FK target | Match? |
|---|---|---|---|---|---|---|
| User | uuid | uuid | YES | roles.role_id | — | role is a column in Django |
| FarmerProfile | uuid | uuid | YES | users.user_id | User | YES |
| BuyerProfile | uuid | uuid | YES | users.user_id | User | YES |
| TransporterProfile | uuid | uuid | YES | users.user_id | User | YES |
| ProductListing | uuid | uuid | YES | farmer_id, category_id | FarmerProfile, (category) | YES |
| Order | uuid | uuid | YES | buyer_id, delivery_address_id | BuyerProfile | PARTIAL (address missing) |
| OrderItem | uuid | bigint | NO | 9 FKs incl. order, fulfilment, listing, farmer | Order, Listing, FarmerProfile | PARTIAL |
| Payment | uuid | uuid | YES | orders.order_id | Order | YES |
| Delivery | uuid | uuid | YES | order_fulfilments.fulfilment_id, transporter_id | Order, TransporterProfile | NO (links fulfilment) |
| MarketPrice | uuid | bigint | NO | users.user_id | User | PARTIAL |
| Notification | uuid | uuid | YES | users.user_id | User | YES |
| ActivityLog | uuid | bigint | NO | users.user_id | User | PARTIAL |

**Key incompatibilities:**
1. `order_items.order_item_id` is `bigint`; Django `OrderItem.id` is `uuid`. Requires explicit `primary_key=True` with `BigIntegerField`/`BigAutoField` and `db_column='order_item_id'`.
2. `orders.Order` is a single header; DB splits orders into `orders` + `order_fulfilments`. Django `Delivery` references `Order` but DB `deliveries` references `order_fulfilments.fulfilment_id`.
3. `market_prices.market_price_id` and `activity_logs.activity_log_id` / `audit_logs.audit_log_id` / `listing_images.image_id` / `user_addresses.address_id` are `bigint` PKs, not uuid.

## 7. Authentication Reconciliation Design (Deliverable 4)

### 7.1 Problem statement
Django `AbstractUser` (used by `accounts.User`) assumes:
- column `password` (Django PBKDF2 format `pbkdf2_sha256$...`)
- columns `is_superuser`, `is_staff`, `first_name`, `last_name`, `date_joined`
- M2M tables `auth_user_groups`, `auth_user_permissions` (and `auth_group`, `auth_permission`)
- `auth_user` table

Live DB `agrilink.users` has:
- `password_hash` (text) — format **unverified** (0 rows)
- `role_id` (smallint FK → roles), no `is_superuser`/`is_staff`
- no `first_name`/`last_name`/`date_joined` (has `full_name`, `created_at`)
- no Django auth tables; roles are in `agrilink.roles`

### 7.2 Hash-format finding
The `users` table has **0 rows**, so no password hash could be inspected. This is a **critical open risk**. Before implementation, the DBA/engineer must:
- Inspect a sample `password_hash` value (masked in logs, never exposed) to determine the algorithm (Django PBKDF2, bcrypt, argon2, raw SHA-256, etc.).
- Do NOT log or expose full hash values.

### 7.3 Recommended auth design (no DB changes)

1. **Keep `AUTH_USER_MODEL = 'accounts.User'`**, but change base from `AbstractUser` to `AbstractBaseUser + PermissionsMixin` so Django does not require absent columns (`first_name`, `last_name`, `date_joined`, `is_superuser`, `is_staff` as DB columns).
2. **Map fields to existing columns via `db_column`:**
   - `id` → `user_id` (uuid PK)
   - `username` → `username`
   - `email` → `email`
   - `password` → `password_hash` (store/compare via custom hasher if format differs)
   - `role` → resolved from `role_id` via `agrilink.roles` lookup (custom property; read-only)
   - `phone`, `full_name`, `district` → same-named columns
   - `is_active` → `is_active`
   - `last_login` → `last_login_at`
   - `date_joined` → `created_at` (exposed as property)
3. **Custom authentication backend** (`accounts.backends.AgrilinkDatabaseBackend`):
   - `authenticate(username, password)` → look up user by username, verify password against `password_hash`.
   - If hash format == Django PBKDF2 → use `django.contrib.auth.hashers.check_password`.
   - If different (bcrypt/argon2/custom) → register a custom `PasswordHasher` or verify in the backend and optionally re-hash into Django format on next login (requires a `password` write path; with managed=False this needs care).
4. **Roles/permissions:** Derive `is_staff`/`is_superuser` from `role == 'administrator'`. Role-based checks (`is_farmer()`, etc.) already exist and read from `role`. The `roles` lookup table supplies role names. Do NOT create `auth_group`/`auth_user_permissions` (that is Option C).
5. **JWT compatibility:** `rest_framework_simplejwt` identifies users by `pk` (`user_id`). Tokens continue to work as long as `User.pk` = `user_id`. Refresh-token rotation/blacklisting is not configured (`ROTATE_REFRESH_TOKENS=False`), consistent with existing settings.
6. **`manage.py createsuperuser`:** Will fail against `managed=False` table missing `is_superuser`/`is_staff`. Provision administrators via SQL/Script against `agrilink.users` + `agrilink.roles`, or a custom management command. Document this.

### 7.4 What must NOT happen (Phase 9 restriction)
- Do not create `auth_user`/`auth_group` M2M tables.
- Do not alter `password_hash` column or re-hash existing passwords.
- Do not change the `users` table structure.

## 8. Schema & search_path Recommendation (Deliverable 5)

Django does **not** support a schema-qualified `db_table` (e.g. `db_table='agrilink.users'` is treated as a single literal table name containing a dot). The `agrilink` tables must be reachable by unqualified name.

**Recommended:** Set PostgreSQL `search_path` per Django connection via `DATABASES['default']['OPTIONS']['options']`:

```python
"OPTIONS": {
    "sslmode": "require",
    "options": "-c search_path=agrilink,public",
},
```

With `search_path=agrilink,public`:
- Unqualified table names (`users`, `orders`, ...) resolve in `agrilink` first.
- `Meta.db_table` values are the bare table names (`db_table='users'`, etc.).
- `django_migrations`, `django_content_type`, etc. are created in the first schema (`agrilink`) — acceptable; alternatively keep a separate `public` placement by ordering `public,agrilink` and using explicit schema-qualified raw SQL only where needed (not recommended for ORM).

**Effects on existing functions/views:** Existing `agrilink.*` functions/triggers/views use fully-qualified or search_path-resolved names and are unaffected. Setting `search_path` at connection level does not alter database objects (complies with the read-only restriction; to be applied in settings, not in the DB).

**Permissions:** Confirm the `postgres.fgcnyiunefwckjlaqnae` role has SELECT/INSERT/UPDATE/DELETE on `agrilink.*` tables and USAGE on the `agrilink` schema, plus EXECUTE on `agrilink` functions (`sp_create_order_atomic`, etc.). Do not grant or revoke in Phase 9.


## 9. Reconciliation Strategy Evaluation & Recommendation

### Option A — Existing schema mapping (`db_table`/`db_column`, `managed=False`)
| Criterion | Assessment |
|---|---|
| Data integrity | **High** — zero DDL, zero data movement |
| Maintainability | Medium — dual source of truth (DB + models) must be kept in sync manually |
| Django ORM compatibility | Medium — works, but non-uuid bigint PKs, split order/fulfilment, and missing auth columns need workarounds |
| Migration complexity | **Low** — no migrations for managed=False models; only a settings change |
| Stored procs/triggers/views | **Preserved** — table/column names unchanged |
| Long-term scalability | Medium — technical debt until a future controlled migration |
| Security | High — no DB surface change; secrets already in env |

### Option B — Django model restructuring to match DB
| Criterion | Assessment |
|---|---|
| Data integrity | High (no DB changes) |
| Maintainability | Low — large rewrite of models, serializers, views, signals |
| Django ORM compatibility | High for matched tables; auth still problematic |
| Migration complexity | Medium (model changes only, no DB) |
| Stored procs/triggers/views | Preserved |
| Scalability | Medium |

### Option C — Controlled DB schema migration to match Django
| Criterion | Assessment |
|---|---|
| Data integrity | **Low–Medium** — renaming `users`→`accounts_user`, `password_hash`→`password`, adding auth tables, etc. breaks existing `agrilink.*` triggers/procs/views and any external consumers |
| Maintainability | High (single source of truth via Django migrations) |
| Django ORM compatibility | High |
| Migration complexity | **High** — rename tables/columns, add auth tables, update all FKs, revalidate procs/triggers/views |
| Stored procs/triggers/views | **At risk** — would require repointing |
| Scalability | High |
| Security | Medium — DDL on production |

### Recommendation: Option A (with a custom auth backend)

Option A is the only approach that satisfies the Phase 9 read-only constraint and preserves all existing database functionality (triggers, stored procedures, views, FKs). It is also the lowest-risk given the DB is live on Supabase.

Option B is reserved for a later phase if ORM ergonomics prove insufficient. Option C is deferred (possibly post-MVP) because it breaks DB objects and carries data risk.

**Conditional:** If `password_hash` is NOT Django-PBKDF2 and cannot be verified, a custom password hasher or a one-time re-hash-on-login migration becomes necessary — but this is an application-layer change, not a DDL change.

## 10. Migration Strategy (Deliverable 6)

Because all domain models will be `managed=False`, Django will **not** generate or apply migrations for them. The migration plan is therefore:

1. **Create no new migrations** for mapped models. Delete/ignore existing app migrations that attempt to create `accounts_user`, `products_productlisting`, etc. (they would conflict with pre-existing tables).
2. **Mark all existing migrations as unapplied or squash them away** so `django_migrations` does not try to create tables that already exist in `agrilink`.
3. **Settings-only change:** Add `search_path` option and `db_table`/`db_column`/`managed=False` to models (code change — Phase 10, not this phase).
4. **Django system tables:** `django_migrations`, `django_content_type`, `django_session` will be created in `agrilink` (first schema in search_path) on first `migrate`. Verify they do not collide with existing `agrilink` objects (they won't by name).
5. **Reference data:** `roles` (4 rows) and `product_categories` (12 rows) already seeded; do not re-seed.
6. **No data migration needed** (transactional tables are empty). If rows existed, `managed=False` means Django never touches them — safe by default.

> This phase is READ-ONLY: no migrations are executed. The migration strategy above is for approval.

## 11. Risk Assessment (Deliverable 7)

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| `password_hash` not Django-compatible | Medium | High (login broken) | Inspect hash format pre-implementation; use custom hasher/backend |
| `search_path` breaks Django system table placement | Low | Medium | Verify `django_migrations` lands acceptably; test on disposable DB first |
| bigint PK (`order_item_id`) vs Django uuid | Medium | Medium | Explicit `BigIntegerField(primary_key=True)` + `db_column` |
| Split orders/fulfilments breaks Delivery→Order link | Medium | High | Remodel `Order` and add `OrderFulfilment`; Delivery links fulfilment |
| Missing `is_superuser`/`is_staff` blocks `createsuperuser` | High | Medium | Custom admin provisioning script; document |
| Existing triggers/procs reference renamed objects | Low (avoided by Option A) | Critical | Option A changes no names — verified |
| Accidental DDL against production | Low | Critical | Read-only phase; test on disposable test DB first; `TEST_DB_NAME` separate |

## 12. Recommended Implementation Architecture (Deliverable 8)

```
Browser → Next.js BFF → Django REST API → Django ORM
                                            ↓
                                    search_path=agrilink,public
                                            ↓
                                    Supabase PostgreSQL 17 (agrilink schema)
                                    tables, triggers, procs, views (unchanged)
```

**Application-layer changes (Phase 10+, not now):**
- `accounts/models.py`: `User(AbstractBaseUser, PermissionsMixin)` with `db_table='users'`, `db_column` mappings, `managed=False`.
- `accounts/backends.py`: `AgrilinkDatabaseBackend` authenticating against `password_hash`.
- `settings.py`: `AUTHENTICATION_BACKENDS`, `DATABASES.OPTIONS.options` (`search_path`), keep `AUTH_USER_MODEL='accounts.User'`.
- All other apps: add `managed=False` + `db_table`/`db_column` where names differ.
- Remove/replace migrations that create conflicting tables.
- Signals (`accounts.signals`) creating profiles on `User.save` remain valid if profiles are 1:1 on `user_id`.

**Database layer (unchanged in Phase 9):**
- `agrilink` schema, all 23 tables, 2 views, 13 triggers, 4+ stored procedures, roles/product_categories reference data.

## 13. Phased Implementation Roadmap (Deliverable 9)

**Phase 9a (this document) — Design & approval** — READ-ONLY. No code/DB changes.

**Phase 9b — Pre-implementation verification (read-only, no DDL):**
- Inspect `password_hash` format from a sample row (masked output only).
- Confirm `postgres.fgcnyiunefwckjlaqnae` role privileges on `agrilink.*` (USAGE, SELECT/INSERT/UPDATE/DELETE, EXECUTE).
- Verify `search_path` behavior on a disposable test database.

**Phase 10 — Application mapping (code only):**
- Update `accounts.models.User`, profile models, order/payment/delivery models with `managed=False`, `db_table`, `db_column`.
- Implement custom auth backend; wire `AUTHENTICATION_BACKENDS`.
- Add `search_path` to `DATABASES.OPTIONS`.
- Address/retire conflicting migrations.

**Phase 11 — Testing on disposable DB:**
- Run against a copy of `agrilink` (not production). Verify login, registration, order flow, JWT issuance.
- Confirm triggers/procs still fire (e.g. `set_updated_at`, order totals recalc).

**Phase 12 — Production cutover (approval-gated):**
- Deploy settings + code. No DB migration run. Verify read/write against live `agrilink`.

## 14. Rollback & Backup Strategy (Deliverable 10)

- **Supabase backup:** Rely on Supabase's automated point-in-time recovery and scheduled backups; verify backup schedule and retention before cutover.
- **Pre-cutover dump:** Take a `pg_dump` (schema + data) of the `agrilink` schema to a secure location as an offline rollback artifact.
- **Rollback trigger:** If authentication or ORM mapping fails in production, revert `settings.py` and model `Meta` changes (code rollback) — no DDL to reverse because none was applied.
- **No forward DDL rollback needed** under Option A (no schema objects created/altered).
- **Test database safety:** `TEST_DB_NAME=test_agrilink_db` differs from `DB_NAME=postgres`. Ensure pytest-Django targets only `TEST_DB_NAME` and never `postgres`. Add a guard refusing to run tests/migrations when `DB_NAME == TEST_DB_NAME` (already present in settings).

## 15. Environment Safety Recommendations (from Section 6)

| Finding | Recommendation |
|---|---|
| `.env` committed with real `SECRET_KEY` and `DB_PASSWORD` | Remove `.env` from version control (`.gitignore`), rotate the exposed DB password and SECRET_KEY, use `.env.example` only |
| `DEBUG=True` in `.env` | Set `DEBUG=False` in production; use separate dev/prod settings or env-driven config |
| No dev/prod config separation | Introduce `DEBUG`-driven or environment-specific settings; never hardcode production secrets |
| Test DB could target production | `TEST_DB_NAME != DB_NAME` is enforced in settings; keep it; add CI guard to block tests/migrations when targeting `postgres` |
| Secrets protection | Store `SECRET_KEY`, `DB_PASSWORD` in a secrets manager (Supabase dashboard / env), not in repo |

## 16. Exact Files & Database Objects Involved (for the approved implementation)

### Application files (to be modified in Phase 10, NOT now)
- `backend/agrilink/settings.py` — `DATABASES.OPTIONS.options` (search_path), `AUTHENTICATION_BACKENDS`
- `backend/accounts/models.py` — `User` base class, `db_table='users'`, `db_column` mappings, `managed=False`
- `backend/accounts/backends.py` — new custom authentication backend
- `backend/farmers/models.py`, `buyers/models.py`, `transporters/models.py`, `products/models.py`, `orders/models.py`, `payments/models.py`, `deliveries/models.py`, `market_prices/models.py`, `notifications/models.py` — `managed=False`, `db_table`, `db_column` as per matrix
- `backend/accounts/migrations/0001_initial.py` and sibling migrations — review/retire conflicting `CreateModel` operations

### Database objects (REFERENCE ONLY — not to be modified in Phase 9)
- Schema: `agrilink`
- Tables mapped: `users`, `farmer_profiles`, `buyer_profiles`, `transporter_profiles`, `product_listings`, `orders`, `order_fulfilments`, `order_items`, `payments`, `deliveries`, `market_prices`, `notifications`, `activity_logs`
- Tables left to DB (no Django model): `roles`, `product_categories`, `order_status_history`, `delivery_status_history`, `fulfilment_status_history`, `escrow_transactions`, `payment_allocations`, `listing_images`, `user_addresses`, `audit_logs`
- Views: `v_active_listings_market`, `v_order_fulfilment_summary`
- Triggers: `trg_*_updated_at`, `trg_orders_status_history`, `trg_order_fulfilments_status_history`, `trg_order_items_recalc_totals`
- Functions: `agrilink.set_updated_at`, `sp_create_order_atomic`, `sp_cancel_order_and_restock`, `sp_release_fulfilment_escrow`

---

## Approval Request

This design is complete and read-only. **No database or code changes have been made.**

Please review and provide explicit approval before I proceed to Phase 10 (implementation of the model mapping, custom authentication backend, and settings changes). In particular, confirm:

1. Acceptance of Option A (schema mapping + `managed=False` + `search_path`) as the reconciliation strategy.
2. The authentication approach (custom backend, `AbstractBaseUser` + `PermissionsMixin`, role-based admin flags) pending `password_hash` format verification.
3. Whether to proceed with the pre-implementation verification (hash-format inspection, privilege check) as a read-only step.
