# Implementation roadmap

This roadmap records intended phases, not completed functionality. Dates are intentionally omitted until scope and dependencies are approved.

| Phase | Scope | Preconditions / acceptance |
|---|---|---|
| 3.2 Foundation | Reported complete: Next.js/TypeScript/Tailwind shared shell, UI, BFF foundation, checks | Frontend checks reverified 2026-11-28: 12 tests, typecheck, lint and build passed. |
| 3.3 Authentication and onboarding | Implemented for farmer/buyer login, registration, profile completion, role routing, logout and expired-session UX. Transporter onboarding deferred pending backend contract correction. | Frontend checks passed: 42 tests, typecheck, lint and production build. Live Django integration remains unverified. |
| 3.4 Admin portal | Users, orders, reports/activity, supported operations | Admin listing/payment capabilities are missing; only implement verified APIs. |
| 3.5 Farmer portal | Profile, listings/inventory, order decisions, market info | Validate profile/listing/order payload contracts and ownership. |
| 3.6 Buyer portal | Browse, cart/order, simulated payment, delivery, confirmation | Buyer lifecycle acceptance E2E is release-blocking; isolated DB required. |
| 3.7 Transporter portal | Assigned deliveries and milestone history | Clarify pending-assignment exposure and assignment response behavior. |
| 3.8 Business workflows | Business features only if backend roles and permissions support them | Business buyer profile type is not distinct authorization. Scope backend support first. |
| 3.9 Acceptance/release | Integration/E2E, authorization, accessibility, responsive, security and deployment | Verify Supabase migration/backup/restore and deployment operations separately. |

Do not begin Phase 3.3 as part of this documentation task.

