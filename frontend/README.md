# AgriLink SL Frontend

Next.js App Router foundation for Django REST API. PostgreSQL/Supabase is accessed by Django only. See [frontend reference](docs/FRONTEND_REFERENCE.md), [API mapping](../docs/api/API_AND_PORTAL_MAPPING.md), and [setup](../docs/development/DEVELOPMENT_SETUP.md).

Use Node LTS (checked-in `.nvmrc` selects major 26) and npm. Copy `.env.example` to `.env.local`; set server-only `DJANGO_API_BASE_URL` to an isolated development backend. Never expose API origins, JWTs, credentials or secrets via `NEXT_PUBLIC_*`.

```powershell
npm install
npm run dev
npm run lint
npm run typecheck
npm test
npm run build
```

Foundation includes shared green/white shell and UI, server Django client, allowlisted same-origin BFF, login/session/logout cookie handlers and Vitest/Testing Library. Phase 3.3 adds username/password login, farmer/buyer registration, farmer/buyer profile completion, server-side protected role dashboards, role-based redirects, logout and expired-session handling. Transporter onboarding is deferred because the backend transporter profile contract is inconsistent. Portal navigation remains disabled scaffolding beyond the authenticated shell; no portal business screens are complete.

## Public website

The public marketing routes are `/`, `/about`, `/services`, `/marketplace`, `/marketplace/[listingId]`, and `/contact`. They use a separate marketing shell. Marketplace listing reads pass through the same-origin BFF to Django; product listing data currently has no image field. Public filters are applied one at a time because Django replaces, rather than combines, the individual filter querysets. Contact information and message submission are not shown until verified details or an endpoint are supplied. See [public website implementation and screenshots](../docs/development/PUBLIC_WEBSITE_IMPLEMENTATION.md).

The BFF attaches access JWT from HttpOnly cookie server-side. Django owns authorization. Cookie clearing is local logout only; Django refresh/revocation/logout endpoints are absent. Registration and login return tokens to the BFF only; browser responses contain user data and field errors, never tokens. Payment/escrow remains simulated. The buyer order-to-delivery-to-confirmation acceptance journey is a release gate once screens exist, but is not currently implemented as E2E. See [frontend security and test details](docs/FRONTEND_REFERENCE.md).
