# AgriLink SL — Phase 8.2: Django ↔ Supabase Schema Reconciliation Design

**Status:** DESIGN ONLY — awaiting explicit approval before any Phase 8.3 change.
**Database:** Supabase PostgreSQL 17.12 (Session Pooler), schema `agrilink` (23 base tables + 2 views).
**Constraint:** No Django files, Supabase configuration, database roles, SQL objects, records, migrations, dependencies, or frontend files were modified. Only read-only catalog queries were executed. Secrets were never printed.

---

## 1. Complete Django-to-PostgreSQL Mapping

All application tables are in schema `agrilink`. All transactional tables are empty; only `roles` (4 rows) and `product_categories` (12 rows) are seeded. Django system tables (`django_migrations`, `django_content_type`, `django_session`, `auth_user`) do not exist anywhere; `public` has 0 tables.

### 1.1 users
- **DB:** `user_id` uuid PK (default gen_random_uuid); `role_id` smallint NOT NULL FK→`roles.role_id`; `username` varchar(80) NOT NULL UNIQUE; `email` varchar(254) NOT NULL UNIQUE; `password_hash` text NOT NULL; `phone` varchar(25) NOT NULL UNIQUE; `full_name` varchar(160) NOT NULL; `district` varchar(100) NOT NULL; `is_active` bool NOT NULL default true; `last_login_at` timestamptz NULL; `created_at`,`updated_at` timestamptz NOT NULL.
- **Django:** `accounts.User(AbstractUser)` table `accounts_user`, `id` uuid, `password`, `role` varchar(20), `is_superuser`, `is_staff`, `first_name`, `last_name`, `date_joined`, `last_login`, `phone`, `full_name`, `district`, `created_at`, `updated_at`.
- **Indexes:** pkey(user_id), uq_users_username, uq_users_email, uq_users_phone, idx_users_district, idx_users_role_active.
- **Triggers:** `trg_users_updated_at` (set_updated_at).
- **Mapping changes:** `db_table='users'`, `managed=False`; `id`→`db_column='user_id'`; `password`→`db_column='password_hash'`; `role` becomes read-only property resolved from `role_id`→`roles.role_code` (case-folded lowercase); drop `is_superuser`/`is_staff`/`first_name`/`last_name`/`date_joined` as columns (derive `is_staff`/`is_superuser` from role=='ADMINISTRATOR'); `last_login`→`last_login_at`; `date_joined` property over `created_at`. Base → `AbstractBaseUser + PermissionsMixin`.

### 1.2 roles (reference)
- **DB:** `role_id` smallint PK; `role_code` varchar(30) UNIQUE CHECK∈{FARMER,BUYER,TRANSPORTER,ADMINISTRATOR}; `role_name` varchar(60); `description` text NULL; `created_at`.
- **Django:** none.
- **Mapping:** new read-only `Role` model (`db_table='roles'`, `managed=False`) or lookup helper. `role_code` is UPPERCASE.

### 1.3 farmer_profiles
- **DB:** `farmer_id` uuid PK/FK→users; `farm_location` text NOT NULL; `farm_size_hectares` numeric(12,2) NULL CHECK≥0; `community` varchar(140) NULL; `created_at`,`updated_at`.
- **Django:** `farmers.FarmerProfile` (`id` uuid, `user` OneToOne, `farm_location` varchar(255), `farm_size_hectares` Float, `community` varchar(255), timestamps).
- **Mapping:** `db_table='farmer_profiles'`, `id`→`farmer_id`, `user`→`user_id`; Float→Numeric(12,2).

### 1.4 buyer_profiles
- **DB:** `buyer_id` uuid PK/FK→users; `buyer_type` varchar(40) NOT NULL CHECK∈{individual,retailer,wholesaler,processor,institution,other}; `business_name` varchar(180) NULL; `created_at`,`updated_at`.
- **Django:** `buyers.BuyerProfile` (`buyer_type` choices **individual/business**).
- **Mapping:** `db_table='buyer_profiles'`, `id`→`buyer_id`; **`buyer_type` choices must change** (DB has no `business`). See §10 decision.

### 1.5 transporter_profiles
- **DB:** `transporter_id` uuid PK/FK→users; `vehicle_type` varchar(80) NOT NULL; `vehicle_capacity_kg` numeric(12,2) NOT NULL CHECK>0; `operating_locations` text NOT NULL default ''; `availability_status` varchar(20) CHECK∈{available,busy,unavailable}; `created_at`,`updated_at`.
- **Django:** `transporters.TransporterProfile` (`vehicle_capacity_kg` Float default 0, `vehicle_type` blank ok).
- **Mapping:** `db_table`, `id`→`transporter_id`, Float→Numeric(12,2); DB requires vehicle_type NOT NULL and capacity>0.

### 1.6 product_listings
- **DB:** `listing_id` uuid PK; `farmer_id` FK→farmer_profiles; `category_id` smallint NOT NULL FK→product_categories; `product_name` varchar(150); `quantity_available` numeric(14,3); `unit` varchar(30); `price_per_unit` numeric(14,2); `currency_code` bpchar default 'SLE'; `description` text default ''; `collection_location` text; `is_active`; `created_at`,`updated_at`.
- **Django:** `products.ProductListing` (`category` CharField choices, `collection_location` varchar(255)).
- **Mapping:** `db_table='product_listings'`, `id`→`listing_id`, `farmer`→`farmer_id`; **`category` string → `category_id` FK** (category lookup); add read-only `currency_code`.

### 1.7 product_categories (reference)
- **DB:** `category_id` smallint PK; `category_name` varchar(80) UNIQUE; `description` NULL; `is_active`; `created_at`.
- **Django:** none. Needed for `category`↔`category_id` mapping.

### 1.8 orders
- **DB:** `order_id` uuid PK; `order_reference` varchar(40) UNIQUE; `buyer_id` FK→buyer_profiles; `delivery_address_id` bigint FK→user_addresses NULL; `status` varchar(30) CHECK (12 statuses); `subtotal` numeric(14,2); `total_value` numeric(14,2); `currency_code`; `buyer_notes` text NULL; `placed_at`; `updated_at`; `completed_at` NULL; `cancelled_at` NULL.
- **Django:** `orders.Order` (`id`, `order_reference`, `buyer` FK, `status`, `subtotal`, `total_value`, `created_at`, `updated_at`).
- **Mapping:** `db_table='orders'`, `id`→`order_id`, `buyer`→`buyer_id`; **`created_at`→`placed_at`**; add read-only `currency_code`, `buyer_notes`, `delivery_address_id`, `completed_at`, `cancelled_at`.

### 1.9 order_fulfilments (no Django model today)
- **DB:** `fulfilment_id` uuid PK; `order_id` FK→orders; `farmer_id` FK→farmer_profiles; `status` varchar(30) CHECK (13 statuses); `subtotal` numeric(14,2); `created_at`,`updated_at`; UNIQUE(order_id,farmer_id).
- **Mapping:** new `OrderFulfilment` model, `managed=False`. Per-farmer fulfilment layer.

### 1.10 order_items
- **DB:** `order_item_id` **bigint** PK; `order_id` FK; `fulfilment_id` FK→order_fulfilments; `listing_id` FK; `farmer_id` FK; `quantity` numeric(14,3) CHECK>0; `unit` varchar(30); `unit_price` numeric(14,2); `line_total` numeric(14,2) NULL; `created_at` (no updated_at).
- **Django:** `orders.OrderItem` (`id` uuid, `order` FK, `listing` FK, `farmer` FK, `quantity`, `unit_price`, `subtotal` property).
- **Mapping:** `db_table='order_items'`, `id`→`order_item_id` **BigIntegerField PK**, `order`→`order_id`, add `fulfilment_id`, `listing`→`listing_id`, `farmer`→`farmer_id`, add `unit`, `line_total` (replace `subtotal` property).
- **Trigger:** `trg_order_items_recalc_totals` recomputes totals on INSERT/UPDATE/DELETE → Django must not write `line_total`/totals.

### 1.11 payments
- **DB:** `payment_id` uuid PK; `payment_reference` varchar(50) UNIQUE; `order_id` FK **UNIQUE**; `amount` numeric(14,2) CHECK>0; `currency_code`; `method` varchar(40); `status` varchar(20) CHECK∈{Pending,Successful,Failed,Refunded,Disputed}; `held`,`released` bool; `provider_reference` varchar(160) NULL; `is_simulated` bool default true; `initiated_at`; `confirmed_at` NULL; `released_at` NULL; `updated_at`.
- **Django:** `payments.Payment` (status incl. **Held/Released**, `created_at`).
- **Mapping:** `db_table='payments'`, `id`→`payment_id`, `order`→`order_id`; **`created_at`→`initiated_at`**; add `provider_reference`, `is_simulated`, `currency_code`; **DB CHECK forbids Held/Released** → escrow via `escrow_transactions`/`payment_allocations`.

### 1.12 deliveries
- **DB:** `delivery_id` uuid PK; `delivery_reference` varchar(50) UNIQUE; `fulfilment_id` FK→order_fulfilments (**NOT orders**); `transporter_id` FK NULL; `pickup_location` text; `destination` text; `estimated_cost` numeric(14,2) CHECK≥0; `currency_code`; `status` varchar(30) CHECK (8 statuses); `confirmed_at` NULL; `created_at`,`updated_at`. **No `buyer_confirmed_at` column.**
- **Django:** `deliveries.Delivery` (`order` OneToOne, `buyer_confirmed_at`).
- **Mapping:** `db_table='deliveries'`, `id`→`delivery_id`, **`order`→`fulfilment_id`**, `transporter`→`transporter_id`; **buyer_confirmed_at gap** (§10).

### 1.13 notifications
- **DB:** `notification_id` uuid PK; `user_id` FK; `message` text; `notification_type` varchar(40) default 'info'; `is_read`; `created_at`; `read_at` NULL.
- **Django:** `notifications.Notification` (`updated_at`).
- **Mapping:** `db_table='notifications'`, `id`→`notification_id`, `user`→`user_id`; **`updated_at`→`read_at`**. Trigger `trg_notifications_read_at` sets read_at.

### 1.14 activity_logs
- **DB:** `activity_log_id` **bigint** PK; `user_id` FK NULL; `action` varchar(160); `entity_type` varchar(100); `entity_id` varchar(100); `details` jsonb NULL; `created_at` (no updated_at).
- **Django:** `notifications.ActivityLog` (`id` uuid, `updated_at`).
- **Mapping:** `db_table='activity_logs'`, `id`→`activity_log_id` BigInteger PK, `user`→`user_id`; add `details` jsonb; drop `updated_at`.

### 1.15 audit_logs (no Django model)
- **DB:** `audit_log_id` bigint PK; `actor_user_id` FK NULL; `action` varchar(120); `entity_name` varchar(120); `entity_id` varchar(120) NULL; `old_values` jsonb; `new_values` jsonb; `ip_address` inet; `user_agent` text; `created_at`.
- **Mapping:** optional read-only model.

### 1.16 market_prices
- **DB:** `market_price_id` **bigint** PK; `product_name` varchar(150); `location` varchar(180); `price_per_unit` numeric(14,2); `currency_code`; `unit` varchar(30); `observation_date` **date**; `entered_by` uuid FK NULL; `is_verified` bool; `created_at`.
- **Django:** `market_prices.MarketPrice` (`id` uuid, `observation_date` DateTimeField).
- **Mapping:** `db_table='market_prices'`, `id`→`market_price_id` BigInteger PK; DateTime→Date; add `unit`,`currency_code`,`entered_by`,`is_verified`.

### 1.17 user_addresses (no Django model)
- **DB:** `address_id` bigint PK; `user_id` FK; `address_label`; `district`; `community` NULL; `town_or_village` NULL; `address_details` NULL; `latitude`/`longitude` numeric(10,7) NULL; `is_default`; `created_at`; partial unique one default per user.
- **Mapping:** optional read/write model; target of `orders.delivery_address_id`.

### 1.18 listing_images (no Django model)
- **DB:** `image_id` bigint PK; `listing_id` FK; `image_url` text; `display_order` smallint default 1; `created_at`; UNIQUE(listing_id,display_order).

### 1.19 escrow_transactions (no Django model)
- **DB:** `escrow_transaction_id` uuid PK; `payment_id` FK; `fulfilment_id` FK NULL; `transaction_type` varchar(20) CHECK∈{HOLD,RELEASE,REFUND}; `amount` numeric(14,2) CHECK>0; `currency_code`; `related_user_id` FK NULL; `reference_note` NULL; `created_at`.
- **Mapping:** replaces Django Held/Released escrow transitions.

### 1.20 payment_allocations (no Django model)
- **DB:** `allocation_id` uuid PK; `payment_id` FK; `fulfilment_id` FK; `amount` numeric(14,2) CHECK>0; `currency_code`; `created_at`; UNIQUE(payment_id,fulfilment_id).
- **Mapping:** per-farmer settlement/commission ledger.

### 1.21 status history tables (no Django models)
- `order_status_history` (`history_id` bigint PK; `order_id` FK; `previous_status`; `new_status`; `changed_by` FK; `change_note`; `changed_at`).
- `delivery_status_history` (`history_id` bigint PK; `delivery_id` FK; `previous_status`; `new_status`; `changed_by` FK; `notes`; `changed_at`).
- `fulfilment_status_history` (`history_id` bigint PK; `fulfilment_id` FK; `previous_status`; `new_status`; `changed_by` FK; `change_note`; `changed_at`).
- Written by triggers; read-only models optional.

### 1.22 Views
- `v_active_listings_market` — marketplace rows incl. farmer info + latest market price + `pct_diff_vs_market`.
- `v_order_fulfilment_summary` — order+fulfilment+payment+escrow aggregation (24 columns incl. escrow_held_sle/released_sle/refunded_sle).
- **Mapping:** read-only `managed=False` models.

### 1.23 Triggers / functions / procedures (preserve; do not duplicate)
- **Triggers (17):** `set_updated_at` BEFORE UPDATE on users, farmer_profiles, buyer_profiles, transporter_profiles, product_listings, orders, order_fulfilments, payments, deliveries, notifications; `trg_orders_status_history` (orders INSERT/UPDATE); `trg_fulfilments_status_history` (order_fulfilments INSERT/UPDATE); `trg_order_items_recalc_totals` (order_items INSERT/UPDATE/DELETE); `trg_notifications_read_at`.
- **Functions:** `set_updated_at`, `trg_fn_log_order_status_change`, `trg_fn_log_fulfilment_status_change`, `trg_fn_recalc_order_totals`, `trg_fn_notification_read_at`.
- **Procedures:** `sp_create_order_atomic()`→uuid, `sp_cancel_order_and_restock()`, `sp_release_fulfilment_escrow()`.
- **Consequence:** `updated_at` trigger-maintained (Django must not set); totals trigger-recalculated (Django must not compute); history trigger-written (Django must not insert).

---

## 2. Django Model Architecture
- `managed=False` on all mapped models; `db_table` bare name; `db_column` where names differ; `search_path=agrilink,public` via `DATABASES['default']['OPTIONS']['options']='-c search_path=agrilink,public'`.
- Custom PKs: BigInteger/SmallInteger as noted.
- **Split order/fulfilment:** add `OrderFulfilment`; `Order`=header; `OrderFulfilment`=per-farmer status/subtotal; `OrderItem` links both; `Delivery`→`OrderFulfilment`. Farmer accept/reject maps to `OrderFulfilment.status`.
- ORM-safe: reads. Must call procedures: `sp_create_order_atomic`, `sp_cancel_order_and_restock`, `sp_release_fulfilment_escrow`. Escrow writes go to `escrow_transactions`/`payment_allocations`.
- Custom managers: role/category lookups; read-only querysets for history/audit/views.
- Trigger-owned fields never written by Django.

---

## 3. Authentication Architecture
- `accounts.User(AbstractBaseUser, PermissionsMixin)`, `db_table='users'`, `managed=False`; `id`→`user_id`, `password`→`password_hash`, `last_login`→`last_login_at`; `date_joined` property; `is_staff`/`is_superuser` derived from role=='ADMINISTRATOR'; `role` property via roles lookup (lowercase).
- **Password standard:** adopt Django PBKDF2 (`pbkdf2_sha256`) for all new accounts (no rows exist). Confirm no external writer in 8.3.
- Custom backend `AgrilinkDatabaseBackend` using `check_password`; wire `AUTHENTICATION_BACKENDS`.
- Registration writes `users` + `role_id` + profile (signals already create profiles). `phone` NOT NULL UNIQUE.
- Password change: new `set_password` path later (no contract change now).
- SimpleJWT unchanged (`user.pk`=`user_id`).
- Admin provisioning via custom command/SQL (no `is_superuser` column).
- Activation/deactivation via `is_active` (already implemented).

---

## 4. Migration Strategy
- Convert mapped models to `managed=False` (no CREATEs).
- Retire existing 20 migrations later (no-op `CreateModel` or delete + unmigrated); never `migrate` against `postgres`.
- Only Django system tables created (in `agrilink` first in search_path); verify no collisions.
- `TEST_DB_NAME`≠`DB_NAME` enforced; add CI guard.
- Schema truth = DB; keep migrations minimal.

---

## 5. Least-Privilege DB Role
- Create `agrilink_app` (approval-gated): `GRANT USAGE ON SCHEMA agrilink`; `GRANT SELECT,INSERT,UPDATE,DELETE ON ALL TABLES IN SCHEMA agrilink` (no TRUNCATE/REFERENCES/TRIGGER); `GRANT SELECT` on the 2 views; `GRANT EXECUTE` on `sp_create_order_atomic`, `sp_cancel_order_and_restock`, `sp_release_fulfilment_escrow`.
- `GRANT CREATE ON SCHEMA agrilink` only for one-time system-table creation, then revoke (or place system tables in `public`).
- Runtime connects as `agrilink_app`, never `postgres`.
- **RLS:** bypassed by server-side role; keep RLS disabled for the app role; enforce authz in Django. If direct PostgREST exposure is added later, enable deny-by-default RLS for anon/authenticated.

---

## 6. API Compatibility (no changes this phase)
| Area | Contract | DB reality | Impact |
|---|---|---|---|
| Register/Profile | role lowercase; buyer_type individual/business | role_code UPPERCASE; buyer_type no `business` | map business→DB value (§10) |
| Listing category | category string | category_id FK | mapping layer |
| Order create | single Order.status | orders+fulfilments+items via `sp_create_order_atomic` | reassemble response |
| Order status | single status | order + per-farmer fulfilment status | farmer accept/reject→fulfilment |
| Payments | Held/Released; created_at | CHECK forbids Held/Released; initiated_at; is_simulated/provider_reference | escrow tables; add fields |
| Delivery | links order; buyer_confirmed_at | links fulfilment; no buyer_confirmed_at | blocking gap (§10) |
| Notifications | updated_at | read_at | rename |
| Market prices | datetime | date | type change |
| Reports | Django aggregates | mapped tables | works; sales may need payment_allocations |
| Marketplace | farmer_username/category | view v_active_listings_market | map to view |

---

## 7. Backup & Recovery (do not assume a backup exists)
1. Obtain: Supabase Backups (confirm PITR/schedule) + manual `pg_dump -Fc --schema=agrilink`.
2. Verify: `pg_restore --list`; restore to disposable DB; check roles=4, product_categories=12, transactional=0; views/functions/triggers present.
3. Restore to `test_agrilink_db` (never `postgres`); run read-only + auth checks.
4. Mapping tests: CRUD per model; verify triggers fire.
5. Auth tests: register→login→JWT; bad password; deactivated; admin.
6. Integrity: `sp_create_order_atomic`→`sp_cancel_order_and_restock` (stock restored, history written); `sp_release_fulfilment_escrow`.

---

## 8. Implementation Sequence (8.3+)
- 8.3a: settings `search_path` + least-privilege role (approval-gated SQL); swap runtime user.
- 8.3b: `managed=False` + `db_table`/`db_column`; add `OrderFulfilment`, `Role`, `ProductCategory`, read-only models; `AbstractBaseUser` + auth backend; retire migrations.
- 8.3c: rewire services to `sp_*`; escrow→escrow tables; fix buyer_type/category mappers.
- 8.3d: resolve `buyer_confirmed_at` gap (approved DDL or repurpose `confirmed_at`).
- 8.3e: test on disposable DB; production cutover (no DDL).

---

## 9. Risk Assessment & Unresolved Decisions
**Risks:** password_hash format unverified (High); bigint PK vs uuid (Medium); split order/fulfilment remodel (High); buyer_confirmed_at missing (High); payment Held/Released CHECK conflict (High); buyer_type enum mismatch (Medium); category string↔FK (Medium); superuser runtime (High); no verified backup (High); trigger-owned columns (Medium).

**Unresolved decisions (need approval):**
1. buyer_type: which DB value = frontend "business" buyer.
2. buyer_confirmed_at: add nullable column (DDL) vs reuse `confirmed_at`.
3. password_hash: confirm no external writer; adopt PBKDF2.
4. Escrow: confirm escrow_transactions+payment_allocations replace Held/Released.
5. System-table placement: agrilink vs public.
6. Admin provisioning method.

**Missing information (not guessed):** password_hash sample (0 rows); current role privileges beyond superuser; Supabase backup schedule/retention; any external writer of `agrilink`.

---

# Phase 8.2 Final Decision Review (Resolutions)

This section resolves the ten decision points. It is still design-only: no production objects, migrations, records, roles, frontend files, or credentials were touched.

## R1. Individual vs Business Buyer compatibility (no silent value changes)

**Existing values are preserved exactly.** Nothing is renamed or remapped in the database.

- `agrilink.users.role` is not a column; role is `role_id → agrilink.roles.role_code`. The four `role_code` values are `FARMER`, `BUYER`, `TRANSPORTER`, `ADMINISTRATOR`. Django's lowercase `role` string (`farmer`/`buyer`/`transporter`/`administrator`) is produced by a **read-only, case-folding property** (`role_code.lower()`). No stored value changes.
- `agrilink.buyer_profiles.buyer_type` CHECK allows: `individual`, `retailer`, `wholesaler`, `processor`, `institution`, `other`. It does **not** contain `business`.
- The Django/DB mismatch is only at the **application layer**: the current Django `BuyerProfile.buyer_type` choices are `individual`/`business`, and the frontend "Business Buyer" portal keys off `buyer_type === "business"`.

**Decision (no DB change):** keep the DB CHECK constraint untouched. Introduce an explicit, documented **application-level compatibility map** in the Django model layer (a `BUYER_TYPE_MAP`), not a DB change:

| Frontend/Django concept | Stored `buyer_type` (DB) |
|---|---|
| individual buyer | `individual` |
| business buyer | `retailer` (default business mapping) |

- The mapping is **explicit and configurable** (a single constant), never a silent rename. The DB remains the source of truth; Django exposes a derived `is_business` property (`buyer_type in {retailer, wholesaler, processor, institution}`) and continues to serialize a stable `buyer_type` for the frontend.
- The frontend contract is **not changed in this phase**; the reconciliation layer translates. If the product later wants a literal `business` value, that is a separate, approved DB CHECK change (Phase 9+), not done here.
- **Unresolved (needs product confirmation):** whether all business sub-types (retailer/wholesaler/processor/institution) collapse to one "business" portal experience, or are distinguished. Default assumption: collapse to business; documented.

## R2. Introducing `buyer_confirmed_at` safely

**Problem:** `agrilink.deliveries` has `confirmed_at` (set by the transporter/trigger on delivery) but **no `buyer_confirmed_at`**. The buyer receipt-confirmation step has nowhere to persist.

**Decision — additive, nullable column (the only safe option):**
- Add `buyer_confirmed_at timestamptz NULL` to `agrilink.deliveries` via a **single additive `ALTER TABLE ... ADD COLUMN`** in an approval-gated, non-destructive migration step (Phase 8.3d). This is the only DDL proposed in the entire reconciliation.
- **Impact on existing records:** none. All existing rows (currently 0 transactional rows) receive `NULL`, which correctly means "not yet confirmed". No default/backfill is required; `NULL` is the correct state.
- **Workflow impact:** `Delivery.buyer_confirmed_at` maps to the new column; the buyer `confirm` action sets it (one-way, idempotent — `confirm_delivery` already only sets when `NULL`). The transporter workspace already reads `buyer_confirmed_at`. No status CHECK is altered; `deliveries.status` remains unchanged by confirmation (order completion is a separate escrow step).
- **Rollback:** `ALTER TABLE ... DROP COLUMN buyer_confirmed_at` (safe because the column is additive and nullable; no data loss beyond confirmations, which are re-derivable from audit/activity logs).
- **Alternative rejected:** reusing `confirmed_at` for buyer confirmation would corrupt the transporter-delivered timestamp and is rejected.

## R3. Password hashes in `password_hash` + new/legacy authentication

**Compatibility:** `agrilink.users.password_hash` is `text NOT NULL` — it can store any hash string, including Django's `pbkdf2_sha256$<iterations>$<salt>$<hash>` (~100 chars). No length problem.

**New users:** `User.set_password()` produces a Django PBKDF2 hash; `create_user` writes it to `password_hash`. This is the canonical standard going forward.

**Authentication:** a custom `AgrilinkDatabaseBackend.authenticate(username, password)`:
1. Load user by `username`.
2. `django.contrib.auth.hashers.check_password(password, user.password_hash)`.
3. Reject if `user is None`, not `is_active`, or check fails.
4. On success, if the stored hash is in a legacy/foreign format, `check_password` returns False safely (no exception) — the login simply fails without crashing.

**Legacy users:** there are **0 rows**, so there is no legacy hash to migrate today. The design still defines the path: if a future `password_hash` is not Django-parseable, `identify_hasher()` raises `ValueError`; the backend catches it and treats it as an invalid credential (no crash). A future `set_password` re-hash-on-login is **not** implemented now and would be a separate approved change. **Unverified item (not guessed):** no sample hash exists to confirm format; this is recorded as a pre-8.3 verification step, not an assumption.

## R4. Payments ↔ escrow_transactions ↔ payment_allocations

**Entities and relationships:**
- `payments` (1 per order, `order_id` UNIQUE): the buyer's payment record. `status ∈ {Pending, Successful, Failed, Refunded, Disputed}` (CHECK). `held`/`released` booleans + `is_simulated`, `provider_reference`, `initiated_at`, `confirmed_at`, `released_at`.
- `escrow_transactions` (many per payment): ledger of escrow movements. `transaction_type ∈ {HOLD, RELEASE, REFUND}`, `amount>0`, optional `fulfilment_id`, optional `related_user_id`. FK→`payments.payment_id`.
- `payment_allocations` (many per payment, one per fulfilment): splits a payment across farmer fulfilments. `amount>0`, `fulfilment_id`, FK→`payments.payment_id` and `order_fulfilments.fulfilment_id`, UNIQUE(payment_id, fulfilment_id).

**Invariant that keeps CHECK valid:** `payments.status` never takes `Held`/`Released` (the CHECK forbids them). Instead:
- **Hold:** insert `escrow_transactions(HOLD)`; set `payments.held=true` (status stays `Successful`).
- **Release:** insert `escrow_transactions(RELEASE)`; set `payments.released=true`, `released_at` (status stays `Successful`; `ck_payment_escrow_flags` requires `released → held`, satisfied).
- **Refund:** insert `escrow_transactions(REFUND)`; set `payments.status='Refunded'`, `held=false`, `released=false`.
- **Settlement/commission:** `payment_allocations` rows record each farmer's share; the 5% farmer commission is represented as the difference between the payment amount and the sum of allocations (no DB column added).
- All three are written inside the existing `sp_*`/service transactions; Django does not write trigger-owned columns.

## R5. `search_path` — exact resolution of framework vs application tables

Set per connection: `OPTIONS['options'] = '-c search_path=agrilink,public'`.

**Resolution order:** unqualified names resolve in `agrilink` first, then `public`.

| Object | Created in | Resolved from |
|---|---|---|
| `agrilink.*` app tables (users, orders, …) | `agrilink` (pre-existing) | `agrilink` (first) |
| `django_migrations`, `django_content_type`, `django_session`, `auth_permission` | `agrilink` (first schema on `migrate`) | `agrilink` |
| `auth_user` etc. | **never created** (custom user; `managed=False`) | n/a |

- Because `agrilink` is first, Django's unqualified `db_table='users'` resolves to `agrilink.users` (not any `public.users`, which does not exist).
- Framework tables land in `agrilink` and do not collide with existing names (verified: none exist).
- **Rejected alternative:** `search_path=public,agrilink` would place framework tables in `public` but risks Django resolving a same-named `public` table before `agrilink`; rejected for safety. Keeping `agrilink` first is deterministic.
- **Note:** `django_session` is unused (JWT only) but harmless if created.

## R6. Handling the 20 existing migrations (no deletion, no faking)

Existing migrations (20 files) create `accounts_user`, `products_productlisting`, etc. They must never run against the live DB. Strategy that **preserves history and files**:

1. **Do not delete** any migration file; **do not** `--fake` anything without proof.
2. Convert all mapped models to `managed=False`. With `managed=False`, Django's migration autodetector emits only `AlterModelOptions`/state operations — **no `CreateModel` for DB tables** — so even if migrations were applied they would not create tables.
3. **Retire the historical CreateModel operations by making them state-only** in a **new** migration (Phase 8.3b) that depends on the last existing migration and uses `migrations.RunPython(noop, noop)` plus `SeparateDatabaseAndState(state_operations=[...])` to keep the model state consistent while emitting zero database operations. This preserves the original files and the dependency chain.
4. `migrate` is then run **only** against the disposable test DB (never `postgres`) to create framework tables; the live DB is never migrated.
5. **Proof before any of this:** on the disposable DB, `migrate --plan` must show zero DDL touching `agrilink` app tables; verified in 8.3e.

This keeps migration history intact and future migrations working, without deleting files or faking.

## R7. `agrilink_app` least-privilege role

Created once, approval-gated (Phase 8.3a):
```
CREATE ROLE agrilink_app NOLOGIN;
GRANT USAGE ON SCHEMA agrilink TO agrilink_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA agrilink TO agrilink_app;
GRANT SELECT ON agrilink.v_active_listings_market, agrilink.v_order_fulfilment_summary TO agrilink_app;
GRANT EXECUTE ON FUNCTION agrilink.sp_create_order_atomic() TO agrilink_app;
GRANT EXECUTE ON FUNCTION agrilink.sp_cancel_order_and_restock() TO agrilink_app;
GRANT EXECUTE ON FUNCTION agrilink.sp_release_fulfilment_escrow() TO agrilink_app;
-- one-time, for framework tables only, then REVOKE:
GRANT CREATE ON SCHEMA agrilink TO agrilink_app;  -- revoked after migrate
```
- No `TRUNCATE`, `REFERENCES`, `TRIGGER`, or `CREATE` (post-setup) privileges.
- Django connects as `agrilink_app` (via a Supabase pooler user mapping), never `postgres`.
- Trigger functions are executed by triggers, not called directly, so no EXECUTE grant is needed for them.

## R8. Secure administrator provisioning

Because `users` has no `is_superuser`/`is_staff` columns, `createsuperuser` cannot work. Procedure:
1. Create the admin **row** through a dedicated, audited path: a custom management command `provision_admin` (Phase 8.3b) that inserts into `users` with `role_id` = the `ADMINISTRATOR` role (looked up from `roles`), a PBKDF2 `password_hash`, and required NOT NULL fields.
2. The command requires an explicit `--username` and reads the password from a **prompt/env**, never logs it, and writes an `activity_logs`/`audit_logs` entry.
3. `is_admin()` derives from `role=='administrator'`; `IsAdministrator` then works with no schema change.
4. No superuser flag is stored; Django admin site is not used for user management.

## R9. Backup and restoration evidence

**Not yet performed — no claim of verification is made.** The read-only audit found **no DB backup artifact** in the repo and backups cannot be verified from a read-only session. Required evidence to be produced in Phase 8.3e (and attached to this doc before cutover):
1. `pg_dump -Fc --schema=agrilink` of the live DB to secure storage (approval-gated).
2. `pg_restore --list` output proving the archive is readable.
3. Restore into a **disposable** DB (never `postgres`), then `SELECT count(*)` showing `roles`=4, `product_categories`=12, transactional tables=0, and presence of the 2 views, 17 triggers, 5 functions, 2 procedures.
4. Recorded restore log + row counts. Only after this is a backup "verified".

## R10. Phase 8.3 implementation sequence, rollback, tests

**8.3a — Role + connection (approval-gated SQL):** create `agrilink_app`, grant least privilege, map pooler user, switch `DB_USER` to `agrilink_app`. *Rollback:* revert `DB_USER` to prior role; `DROP ROLE agrilink_app`. *Test:* read-only connect as `agrilink_app`; verify SELECT on tables/views and EXECUTE on procedures.
**8.3b — Model mapping + auth + admin command:** `managed=False`, `db_table`/`db_column`, add `OrderFulfilment`/`Role`/`ProductCategory`/read-only models, `AbstractBaseUser` + `AgrilinkDatabaseBackend`, `provision_admin`, state-only retirement migration. *Rollback:* revert code; no DB change. *Test:* `migrate --plan` on disposable DB shows no app-table DDL; unit tests for role/buyer_type mappers.
**8.3c — Service rewiring + escrow:** order create/cancel via `sp_*`; escrow via `escrow_transactions`/`payment_allocations`. *Rollback:* revert services. *Test:* `sp_create_order_atomic`→`sp_cancel_order_and_restock` stock restored + history rows; escrow hold/release/refund CHECK validity.
**8.3d — `buyer_confirmed_at`:** additive `ALTER TABLE` (approval-gated). *Rollback:* `DROP COLUMN`. *Test:* confirm sets timestamp once; existing rows NULL.
**8.3e — Verification on disposable DB:** restore test (R9), auth tests (register/login/JWT/bad-password/deactivated/admin), mapping CRUD, trigger firing, `migrate --plan` safety, then production cutover with no DDL.

**Global rollback:** every step is code-only except 8.3a (role) and 8.3d (one nullable column), both independently reversible; no destructive operations; `TEST_DB_NAME` guard prevents tests/migrations hitting `postgres`.

---

# Phase 8.3 Execution Log

## 8.3a — Least-privilege role + connection — **BACKUP VERIFIED; role creation still deferred**

**Backup + restore verification (performed, read-only on production):**
- Client tools: used pre-installed PostgreSQL **18.6** `pg_dump`/`pg_restore`/`psql` (newer client, older 17.12 server — supported). No install performed. Password passed only via `PGPASSWORD` env.
- `pg_dump -Fc --schema=agrilink` → `agrilink_backup.dump` (121,774 bytes, 212 TOC entries).
- Created disposable DB `agrilink_restore_check`; `pg_restore` exit 0.
- **Comparison prod vs restored:** tables 23=23, views 2=2, functions 8=8, triggers 17=17, indexes 56=56, FKs 33=33, checks 195=195 (only auto-generated `*_not_null` names differ by OID — semantically identical), row counts identical (roles=4, product_categories=12, transactional=0). **Restore verified.**
- Disposable environment for 8.3e: **`agrilink_restore_check`**.

**Still deferred (production-gated):** role creation, `DB_USER` switch, settings change, DDL, migrations — none applied. Artifact `backend/scripts/agrilink_app_role.sql` remains inert.

**Rollback:** none needed (no production change). Drop `agrilink_restore_check` when done.

**Awaiting explicit approval before any Phase 8.3 implementation.**

## 8.3b — Model mapping + auth + admin command — **CODE-ONLY COMPLETE (models+auth scope)**

**Scope (user-confirmed):** models + auth only, per R10. Serializers/views/admin/services are intentionally left untouched and will not import-check cleanly until 8.3c (expected, documented).

**Models converted to `managed=False` + `db_table`/`db_column` (live `agrilink` schema):**
- `accounts`: `Role` (new, `roles`), `User` (`AbstractBaseUser`+`PermissionsMixin`, `users`; `id`→`user_id`, `password`→`password_hash`, `last_login`→`last_login_at`; `role` read-only lowercase property via `role_ref`→`roles.role_code`; `is_staff`/`is_superuser`/`date_joined` derived; `UserManager.create_user` maps role→`role_id`, PBKDF2), `UserAddress` (`user_addresses`), `AuditLog` (`audit_logs`).
- `farmers.FarmerProfile` (`farmer_profiles`), `buyers.BuyerProfile` (`buyer_profiles` + `BUYER_TYPE_MAP` business→retailer + `is_business`), `transporters.TransporterProfile` (`transporter_profiles`).
- `products`: `ProductCategory` (new, `product_categories`), `ProductListing` (`product_listings`, `category`→`category_id` FK), `ListingImage` (`listing_images`).
- `orders`: `Order` (`orders`, `created_at`→`placed_at`, +currency/buyer_notes/completed_at/cancelled_at/delivery_address_id), `OrderFulfilment` (new, `order_fulfilments`), `OrderItem` (`order_items`, bigint PK, +fulfilment/unit, `line_total` read-only property), `OrderStatusHistory`/`FulfilmentStatusHistory` (read-only).
- `payments`: `Payment` (`payments`, `created_at`→`initiated_at`, +currency/provider_reference/is_simulated; Held/Released removed), `EscrowTransaction` (`escrow_transactions`), `PaymentAllocation` (`payment_allocations`).
- `deliveries`: `Delivery` (`deliveries`, `order`→`fulfilment` FK; `buyer_confirmed_at` intentionally not mapped — 8.3d), `DeliveryStatusHistory` (read-only).
- `market_prices.MarketPrice` (`market_prices`, bigint PK, `observation_date` Date, +unit/currency/entered_by/is_verified).
- `notifications`: `Notification` (`notifications`, `updated_at`→`read_at`), `ActivityLog` (`activity_logs`, bigint PK, +details jsonb).
- `marketplace`: `ActiveListingsMarket` (`v_active_listings_market`), `OrderFulfilmentSummary` (`v_order_fulfilment_summary`) — read-only view models.

**Auth:** `accounts/backends.py` `AgrilinkDatabaseBackend` (check_password against `password_hash`; foreign/unparseable hash → invalid credential, no crash); `AUTHENTICATION_BACKENDS` wired in settings.

**Settings:** `OPTIONS['options']='-c search_path=agrilink,public'` (env `DB_SEARCH_PATH`, default `agrilink,public`, R5). No production DB setting/role/user changed.

**Admin provisioning:** `accounts/management/commands/provision_admin.py` (R8) — `--username/--email/--phone/--full-name/--district`, password via secure prompt (never argv/logged), PBKDF2, `ADMINISTRATOR` role, best-effort activity log. `createsuperuser` intentionally unsupported (no `is_superuser` column).

**Migrations (R6):** 20 historical files preserved; 20 new files added (10 `managed=False`+new-model, 10 `AlterModelTable`). `makemigrations --check` → **No changes detected** (clean). Note: Django's autodetector does not track field-level diffs for models transitioning managed→unmanaged (autodetector.py `kept_model_keys`), so only options/table/new-model ops are emitted — DB-safe (unmanaged models emit no DDL).

**Verification (code-only):**
- `py_compile` on all changed files: pass.
- `makemigrations --check`: No changes detected (exit 0).
- `provision_admin --help`: command registered.
- `manage.py check`: fails **only** on `admin.py` (`admin.E108`/`E116` referencing removed/renamed fields) — the 8.3c-deferred admin rewiring. No model/auth/import errors.

**Not done (deferred by scope):** serializer/view/service/admin rewiring (8.3c), `buyer_confirmed_at` DDL (8.3d), `migrate`/integration on `agrilink_restore_check` (8.3e). No production DB change.

**Rollback:** `git` revert of code; no DB change. Drop `agrilink_restore_check` when done.

**Awaiting explicit approval before 8.3c.**