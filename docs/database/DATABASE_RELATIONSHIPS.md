# Database relationships and safety

## Review scope

Django model and migration source defines the checked-in relational schema. The project context identifies Supabase-hosted PostgreSQL. This review did not connect to Supabase, inspect live schema/migration state, or verify dashboard objects, extensions, triggers, policies, backups or data. The diagram is based on Django foreign keys and one-to-one fields only.

```mermaid
erDiagram
 USER ||--o| FARMER_PROFILE : has
 USER ||--o| BUYER_PROFILE : has
 USER ||--o| TRANSPORTER_PROFILE : has
 FARMER_PROFILE ||--o{ PRODUCT_LISTING : lists
 BUYER_PROFILE ||--o{ ORDER : places
 ORDER ||--|{ ORDER_ITEM : contains
 PRODUCT_LISTING ||--o{ ORDER_ITEM : referenced_by
 FARMER_PROFILE ||--o{ ORDER_ITEM : fulfills
 ORDER ||--o| PAYMENT : has
 ORDER ||--o| DELIVERY : arranged_as
 TRANSPORTER_PROFILE ||--o{ DELIVERY : assigned
 USER ||--o{ NOTIFICATION : receives
 USER ||--o{ ACTIVITY_LOG : actor
```

User is a custom UUID-keyed account. Role profiles are one-to-one. Listings reference farmers; order items reference order, listing and farmer; each order may have one payment and one delivery; delivery may reference a transporter. Notification and activity models reference users. See models for full fields.

## Integrity

Protective deletion behavior preserves transaction history in listing/order/payment/delivery relationships. Constraints enforce nonnegative listing stock/prices and positive order-item quantities/nonnegative prices. Order creation reserves stock under transaction and row locks. Payment and delivery are one-to-one with orders. Constraint migrations preflight and abort on incompatible historical data rather than deleting/revising it.

## Operational safety

Do not run migrations, tests, resets or experimental SQL against production/intended Supabase data. Configure isolated development PostgreSQL and a distinct disposable `TEST_DB_NAME`; pytest can create and drop it. Never run tests until effective DB targets are verified without exposing credentials. No DB operation occurred during this review.
