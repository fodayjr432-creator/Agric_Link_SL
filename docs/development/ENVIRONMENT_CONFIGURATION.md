# Environment configuration

## Backend variables

`backend/.env.example` declares `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`, `TEST_DB_NAME`, and JWT access/refresh lifetimes. Values in the example are placeholders and do not configure a live database. Django requires DB variables to be present. In non-debug mode it requires a strong non-placeholder secret and explicit allowed hosts. Never paste secrets into documentation or logs.

For development, use local PostgreSQL on a dedicated database; use DEBUG=True, local hosts and a locally generated key. A missing development key is generated ephemerally by settings and invalidates signed sessions/tokens after restart. Configure a separate disposable test DB. Verify effective host/name without printing username/password before tests/migrations.

## Frontend variables

`frontend/.env.example` declares only server-side `DJANGO_API_BASE_URL`. Keep it out of `NEXT_PUBLIC_*`. Use a development Django origin, not intended production API.

## Runtime verification limits

This review did not inspect `.env` contents or confirm whether values are present in process environment. It did not verify current Supabase target. Never commit `.env`, `.env.local`, credentials or JWT signing keys.
