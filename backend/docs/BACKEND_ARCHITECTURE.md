# Backend architecture

## Stack and layout

Django, Django REST Framework, SimpleJWT and PostgreSQL (psycopg dependency in `backend/requirements.txt`). Project config is `agrilink/`; reusable shared rules live in `core/`; domain apps are installed in settings and each app owns URL patterns, views, serializers, models, services where needed, admin and tests. This layered organization separates HTTP validation/permissions from business operations and persistence.

## Request lifecycle

Django mounts app URL modules under `/api/`. A view applies authentication/permission and calls serializer/service logic; ORM models persist state. Admin UI is mounted at `/admin/`. The terminal prototype is separate. See [API reference](API_REFERENCE.md) and [business logic](BUSINESS_LOGIC.md).

## Persistence

PostgreSQL only. Models/migrations are checked-in schema source; live Supabase state was not checked. See [database integration](DATABASE_INTEGRATION.md).
