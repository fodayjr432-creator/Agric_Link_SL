# Backend database integration

Django uses PostgreSQL configured through environment variables; SQLite is explicitly unsupported. Models and migrations in each app describe the intended schema. Supabase is the hosted PostgreSQL service according to project context, but this review did not connect to it or inspect its live catalog/migration history.

Django ORM is the only supported app data path. Transaction services use atomic operations and row locks for stock. Protective foreign keys preserve transaction history; unique/one-to-one relationships and check constraints are defined in model/migration source. Read [database architecture](../../docs/database/DATABASE_ARCHITECTURE.md), [relationships](../../docs/database/DATABASE_RELATIONSHIPS.md), and [objects verification register](../../docs/database/DATABASE_OBJECTS.md).

Never run tests, migrations, destructive operations or experiments against intended production data. Pytest can create/drop a dedicated `TEST_DB_NAME`; verify host/name and disposability without printing secrets first.
