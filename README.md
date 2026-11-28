# AgriLink SL

AgriLink SL is an agricultural marketplace project connecting farmers, buyers and transporters in Sierra Leone. Its purpose is to support produce discovery, ordering and logistics workflows. The current repository contains a separate terminal prototype, Django REST API and Next.js frontend foundation.


## Table of contents

- [Features](#features-present)
- [Architecture and data boundary](#architecture-and-data-boundary)
- [Technology stack](#technology-stack)
- [Repository structure](#repository-structure)
- [Setup and verification](#setup-and-verification)
- [Documentation](#documentation)
- [Current status and next phases](#current-status-and-next-phases)
- [Security notes](#security-notes)

## Features present

- Python terminal prototype with in-memory data.
- Django REST APIs for accounts/profiles, listings/marketplace, orders, simulated payments/escrow, deliveries, market prices, notifications and reports.
- PostgreSQL persistence configured through Django; Supabase is the hosted database service per project context.
- Next.js App Router/React/TypeScript foundation, green/white UI, responsive shared shell, BFF/API integration base and frontend unit testing.
- Phase 3.3 authentication: username/password login, farmer/buyer registration, farmer/buyer profile completion, server-side protected role dashboards, role-based redirects, logout and expired-session handling. Transporter onboarding is deferred pending a backend contract fix.

Payments are simulations; no real mobile-money provider or funds transfer is integrated. Portals and their workflows remain in later phases.

## Architecture and data boundary

```mermaid
flowchart LR
 Browser --> Next[Next.js UI and BFF]
 Next --> Django[Django REST API]
 Django --> DB[(PostgreSQL / Supabase)]
 Prototype[Terminal prototype] -. separate, in-memory .-> RAM[(Process memory)]
```

The browser never connects directly to PostgreSQL. Django owns authentication, permissions, business logic and DB access. The Next BFF provides same-origin allowlisted API forwarding and HttpOnly access-cookie handling. Phase 3.3 adds server-side session checks and role-based routing on top of that boundary. See [system architecture](docs/architecture/SYSTEM_ARCHITECTURE.md).

## Technology stack

- Prototype/backend: Python (backend requires 3.11+), Django, Django REST Framework, SimpleJWT, PostgreSQL.
- Frontend: Node.js (checked `.nvmrc` major 26), npm, Next.js 16, React 19, TypeScript, Tailwind CSS v4, shadcn/ui, Vitest and Testing Library.

Use dependency manifests as source of truth for installed package versions. No dependencies were installed/upgraded for this documentation review.

## Repository structure

```text
prototype/   Python terminal app and tests
backend/     Django project, domain apps, migrations and tests
frontend/    Next.js App Router foundation, BFF, components and tests
docs/        System architecture, database, development, quality and project docs
```

## Setup and verification

See [development setup](docs/development/DEVELOPMENT_SETUP.md), [environment configuration](docs/development/ENVIRONMENT_CONFIGURATION.md), [backend README](backend/README.md), and [frontend README](frontend/README.md). Backend requires isolated PostgreSQL. Verify DB target and a separate disposable TEST_DB_NAME before tests/migrations; never target production/intended Supabase.

Commands include `python -m pytest` in backend (only after DB safety verification), `python -m pytest prototype/tests/` for the terminal prototype, and from frontend `npm run dev`, `npm run lint`, `npm run typecheck`, `npm test`, `npm run build`.

## Documentation

- [Docs index](docs/README.md)
- [Architecture and decisions](docs/architecture/SYSTEM_ARCHITECTURE.md), [workflows](docs/architecture/SYSTEM_WORKFLOWS.md)
- [Database architecture, relationships and object verification](docs/database/DATABASE_ARCHITECTURE.md)
- [API and portal mapping](docs/api/API_AND_PORTAL_MAPPING.md)
- [Health report](docs/quality/SYSTEM_HEALTH_REPORT.md), [security review](docs/quality/SECURITY_REVIEW.md), [testing report](docs/quality/TESTING_REPORT.md)
- [Status](docs/project/PROJECT_STATUS.md), [roadmap](docs/project/IMPLEMENTATION_ROADMAP.md), [limitations](docs/quality/KNOWN_LIMITATIONS.md)

## Current status and next phases

Phase 3.2 frontend foundation is complete. Phase 3.3 authentication/onboarding is implemented for farmer and buyer roles, with transporter onboarding deferred because of a verified backend contract inconsistency. Admin, farmer, buyer, transporter and supported business workflows follow. The buyer order-to-delivery-to-confirmation E2E is a release gate once portal screens exist. See [roadmap](docs/project/IMPLEMENTATION_ROADMAP.md).

## Security notes

Keep `.env` files and secrets private; use Django as the only database access layer. The BFF's local cookie clear does not revoke a JWT, and Django refresh/revocation APIs and auth throttling are missing. Phase 3.3 stores access tokens only in HttpOnly cookies and never returns tokens to browser JavaScript. Database live posture was not assessed. Payment flows must be labeled simulated. See [security review](docs/quality/SECURITY_REVIEW.md).


