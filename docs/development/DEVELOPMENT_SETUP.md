# Development setup and environment

Run the prototype, Django backend and Next.js frontend separately. Prototype is in-memory; backend requires PostgreSQL. See backend and frontend READMEs for full commands.

## Django

Create/activate a Python venv in `backend/`, install `requirements.txt`, copy `.env.example` to ignored `.env`. Use isolated development PostgreSQL credentials. Set `TEST_DB_NAME` to a distinct disposable DB. Local development can use DEBUG=True and local ALLOWED_HOSTS; provide a generated random SECRET_KEY in `.env` for stable signed tokens. Never hardcode, commit or print secrets. DEBUG=False requires a strong non-placeholder SECRET_KEY and explicit ALLOWED_HOSTS. PostgreSQL settings are mandatory. Check effective target before migration or tests; pytest can create/drop the test DB. Never point at production/intended Supabase data.

## Next.js

Use npm and Node LTS (current checked-in `.nvmrc` selects major 26). In `frontend/`, install dependencies, copy `.env.example` to `.env.local` and set server-only `DJANGO_API_BASE_URL` to isolated development Django. Never put API origin, JWTs or credentials in `NEXT_PUBLIC_*`. Commands: dev, lint, typecheck, test, build via npm scripts.

This review did not read `.env` values or contact PostgreSQL/Supabase.
