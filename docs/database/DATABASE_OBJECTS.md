# Database objects verification register

This register distinguishes checked-in source declarations from live database state. No direct database access occurred in the documentation review.

| Object | Repository evidence | Live Supabase status |
|---|---|---|
| Tables for declared Django models | Models and app migrations in accounts, profiles, products, orders, payments, deliveries, market_prices, notifications | Not inspected; migration application state unverified. |
| `marketplace` and `reports` models | App model modules exist, but model source contains no concrete model declarations in the inspected inventory | Do not assume dedicated tables exist. |
| Indexes / unique relationships | Django model `Meta.indexes`, UUID/unique fields, one-to-one relations and migrations | Source-defined; live presence unverified. |
| Check constraints | Product nonnegative quantity/price; order item positive quantity/nonnegative unit price | Source-defined; live presence unverified. |
| Views, triggers, stored procedures/functions | No repository SQL declaration was found in the inspected source inventory | Unknown; must verify via authorized catalog review. |
| RLS policies / Supabase policies | No checked-in declaration reviewed | Unknown; must verify separately. |
| Backups and restore | No operational evidence inspected | Unknown. |

Update this register only from migrations/scripts or an authorized read-only catalog report. Do not document unknowns as absent in the live database.
