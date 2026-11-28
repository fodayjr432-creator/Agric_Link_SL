# Database architecture

## Access pattern

Django settings configure PostgreSQL and load connection values from environment. The project context identifies Supabase as host. Next.js and browser code do not connect to PostgreSQL; all reads/writes pass through Django ORM/services. Backend models/migrations are the verified schema source for this review.

## Scope and object inventory

Repository contains Django migrations per domain app and model declarations for accounts, farmer/buyer/transporter profiles, product listings, orders/order items, payments, deliveries, market prices, notifications and activity logs. Reports/marketplace apps include API/service logic; repository review did not verify whether they create independent physical database tables. See [object verification register](DATABASE_OBJECTS.md).

## Transactions and integrity

Inventory reservation uses transactional listing locks. Foreign-key protections preserve historical relations; one-to-one payment/delivery links enforce uniqueness per order. Quantity/price check constraints are declared on product listings and order items. Application state transitions guard order/payment/delivery status; DB constraints complement, but do not replace, service invariants.

## Live environment

Supabase catalog, SQL functions, views, triggers, row-level security policies, extensions, backups, connection pooling, and migration deployment state were not inspected because this task did not connect to the DB. Do not infer their existence. Verify only through approved read-only operational access separately. Never execute destructive or experimental SQL on production/intended DB.
