# System architecture

## System boundary

The repository contains a Python terminal prototype, a Django REST Framework API and a Next.js App Router frontend foundation. They are separate applications. The prototype stores data in memory. Django is the API and persistence owner; PostgreSQL is hosted on Supabase per project context. The browser must never connect directly to PostgreSQL.

```mermaid
flowchart LR
 Browser[Browser] --> Next[Next.js UI and same-origin BFF]
 Next -->|HTTP JSON, server-side bearer| Django[Django REST Framework]
 Django --> PG[(PostgreSQL / Supabase)]
 Prototype[Python terminal prototype] -. separate, in-memory .-> Memory[(Process memory)]
```

Django app modules cover accounts and role profiles, products, marketplace, orders, payments, deliveries, market prices, notifications and reports. `core` holds shared constants, validators, audit and exceptions. APIs are mounted beneath `/api/`; Django admin is `/admin/`.

## Frontend state

The current Next.js foundation contains a responsive shared shell, reusable UI, role-oriented disabled navigation, API utilities, BFF and auth cookie handlers. It does not contain completed role portals, login/register screens or role routing. A `business-buyer` navigation concept is not a backend role: the backend roles are farmer, buyer, transporter and administrator.

## Trust boundaries

- Django owns authorization, ownership checks, business rules, transactions and database access. UI role checks are not security controls.
- Browser calls use the Next.js same-origin BFF; it uses an HttpOnly access-token cookie and forwards allowlisted paths/methods to Django.
- `DJANGO_API_BASE_URL` is server-only. Never expose credentials or JWTs via `NEXT_PUBLIC_*`.
- Payments/escrow are simulations only.

Deploy Next.js and Django as separate services with environment-specific origins and secrets. Live Supabase configuration, schema state, deployment topology and operational controls were not inspected.
