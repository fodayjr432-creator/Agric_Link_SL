# AgriLink SL Django backend

Django REST Framework API and PostgreSQL migrations. Payments and escrow are simulations, not real-money transactions. See [backend reference](docs/BACKEND_REFERENCE.md), [API map](../docs/api/API_AND_PORTAL_MAPPING.md), and [database relationships](../docs/database/DATABASE_RELATIONSHIPS.md).

## Requirements and setup

Use Python 3.11+ and PostgreSQL (SQLite unsupported). From `backend/`:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Set ignored `.env` to an isolated development database, not production/intended Supabase. Set TEST_DB_NAME to a separate disposable DB. Use DEBUG=True and local ALLOWED_HOSTS for local dev, with generated random SECRET_KEY stored only in `.env`. Never hardcode, commit or print secrets. In DEBUG mode a missing secret gets an ephemeral key and invalidates signed tokens after restart. DEBUG=False requires a strong non-placeholder key and ALLOWED_HOSTS; production secure-cookie/HTTPS/HSTS defaults apply.

Run `python manage.py check` after verifying settings. Migrate only a confirmed development target with backup.

## Test database safety

Pytest may create/drop `TEST_DB_NAME` (default `test_<DB_NAME>`). Confirm main DB is not production/intended, test DB is distinct/disposable, and permissions are appropriate before `python -m pytest -q`. Do not use `--reuse-db` without understanding contents. PostgreSQL is required for row-lock tests. See [testing report](../docs/quality/TESTING_REPORT.md). No DB operations/tests were performed for this docs update.

## API and business rules

JWT bearer auth; public registration excludes administrator. Service-level checks repeat role and ownership. Order placement reserves stock transactionally; integrity constraints protect quantities and prices. Delivery confirmation and escrow release are state gated. See backend reference and route mapping. Supabase live schema/migration state was not inspected.
