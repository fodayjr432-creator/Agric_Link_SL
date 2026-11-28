# AgriLink SL Django backend

Django REST Framework API and PostgreSQL migrations. Payments and escrow are simulations, not real-money transactions. See [backend reference](docs/BACKEND_REFERENCE.md), [API map](../docs/api/API_AND_PORTAL_MAPPING.md), and [database relationships](../docs/database/DATABASE_RELATIONSHIPS.md).

## Requirements and setup

Use Python 3.11+ and Supabase PostgreSQL (SQLite unsupported). From `backend/`:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

## Supabase configuration

This project connects through the **Supabase Shared Session Pooler** (port `5432`), not a direct connection and not the Transaction Pooler (port `6543`). Copy the placeholders in `backend/.env.example` to the ignored `backend/.env`. In the Supabase dashboard, open **Connect**, choose the **Session pooler** tab, and copy the PostgreSQL connection details. Set `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT` from those details, and keep `DB_SSLMODE=require`. The session pooler requires the project-scoped user `DB_USER=postgres.<project-ref>` and the regional host `DB_HOST=aws-<n>-<region>.pooler.supabase.com`. Do not put these values in frontend environment variables, source files, or Git. Django remains the only application database client; AgriLink continues to use its existing `accounts.User`, Django authentication, and JWT configuration.

Set a strong `SECRET_KEY`, `DEBUG`, and `ALLOWED_HOSTS` for the deployment. In DEBUG mode a missing secret gets an ephemeral key and invalidates signed tokens after restart. DEBUG=False requires a strong non-placeholder key and explicit allowed hosts; production secure-cookie/HTTPS/HSTS defaults apply.

Environment precedence: `.env` is loaded with `override=False`, so any variable already present in the OS/user environment wins over the file. A stray inherited variable (for example a global `DEBUG=release`) silently overrides `.env` and forces `DEBUG=False`. Confirm with `python -c "import os; print(os.getenv('DEBUG'))"` in a clean shell before debugging config issues; unset or correct inherited variables rather than editing code.

## Safe connection verification

From `backend/`, run Django's system checks; these do not apply migrations:

```powershell
python manage.py check
```

To verify that credentials load without printing them, run:

```powershell
python -c "import os; os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'agrilink.settings'); import django; django.setup(); from django.conf import settings; db=settings.DATABASES['default']; print('engine:', db['ENGINE']); print('database configured:', bool(db['NAME'])); print('host configured:', bool(db['HOST'])); print('user configured:', bool(db['USER'])); print('password configured:', bool(db['PASSWORD'])); print('sslmode:', db['OPTIONS'].get('sslmode')); print('user model:', settings.AUTH_USER_MODEL)"
```

For a read-only live connectivity and schema check, `python manage.py dbshell` opens `psql` using Django's configured connection. Run only this query to inspect the active database/schema/search path:

```sql
SELECT current_database(), current_schema(), current_setting('search_path');
```

Exit with `\\q`. This does not change database state. Do not change `search_path` or run migrations until the live schema and migration history have been compared with the checked-in Django models/migrations. The repository does not include the custom SQL schema or a live catalog report, so compatibility with any existing Supabase tables still needs verification. Do not run tests against the intended Supabase database: pytest may create or drop its configured test database.

Authentication note: through the Session Pooler, a wrong password is reported by the pooler as `FATAL: password authentication failed for user "postgres"` even when `DB_USER` is `postgres.<project-ref>`. The pooler strips the project suffix before the backend role check, so this message does not mean the username is wrong. Verify `DB_USER`, `DB_PASSWORD`, and `DB_HOST` against the Supabase Connect panel first; only treat the password as wrong after confirming the username reaches PostgreSQL unchanged (see the diagnostic above, which prints `user configured` without exposing it).

Do not run `migrate` against Supabase until the live schema and migration history have been reviewed for compatibility and a non-destructive migration plan has been approved.

## Test database safety

Django's test runner creates and can destroy the database named by `TEST.NAME` (`TEST_DB_NAME`, default `test_<DB_NAME>`) on the **configured host**. With the Session Pooler host in `.env`, running `pytest` would attempt to create/drop `test_agrilink_db` on the production Supabase server, which is unsafe and may be rejected by the pooler. Use an isolated local PostgreSQL instance for tests (a separate `DB_HOST`/`DB_PORT` pointing at localhost, or a disposable local database) and never point `TEST_DB_NAME` at the production host. Confirm the effective test host, database name, and permissions before `python -m pytest -q`; do not use `--reuse-db` without understanding contents. PostgreSQL is required for row-lock tests. See [testing report](../docs/quality/TESTING_REPORT.md).

## Schema compatibility (live inspection)

A read-only live inspection found the existing AgriLink tables in the **`agrilink` schema** (25 tables), not `public`. The connection `search_path` is `"$user", public, extensions` and does **not** include `agrilink`, and there is no `django_migrations` table. The existing tables use different conventions than the checked-in Django models: e.g. `agrilink.users` has `user_id` PK, `role_id` FK and `password_hash` (vs Django `accounts_user` with `id`, `role` char, `password`, AbstractUser fields); `agrilink.product_listings` uses `listing_id` PK and `category_id` FK (vs `products_productlisting` with `id` and `category` char); `agrilink.orders` uses `order_id` PK (vs `orders_order`). The existing schema is therefore **not compatible** with the current models/migrations. Do not run `migrate` against Supabase: it would create a parallel empty Django schema and not use existing data. Reconciliation (model/`db_table`/`search_path` changes or `managed=False` mapping) must be designed and approved first.

## API and business rules

JWT bearer auth; public registration excludes administrator. Service-level checks repeat role and ownership. Order placement reserves stock transactionally; integrity constraints protect quantities and prices. Delivery confirmation and escrow release are state gated. See backend reference and route mapping.
