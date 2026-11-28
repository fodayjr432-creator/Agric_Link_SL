# Project status

**As of 2026-11-28.** Based on source inspection and safe checks actually run in this review.

| Item | Status |
|---|---|
| Terminal prototype | Separate Python in-memory app. 31 tests passed on 2026-11-28. |
| Django backend | Core API modules present for auth/profiles/listings/orders/simulated payments/deliveries/prices/notifications/reports. Historical result: 82 passed in prior work; not rerun because DB target was unverified. |
| PostgreSQL / Supabase | PostgreSQL configured; project context says Supabase hosts it. Live state unverified and untouched. |
| Frontend foundation | Phase 3.2 foundation. On 2026-11-28: 12 tests across 5 files, typecheck, lint and production build passed. |
| Phase 3.3 | Implemented for farmer/buyer authentication and onboarding. Latest frontend run: 42 tests across 11 files, typecheck, lint and production build passed. Transporter onboarding deferred. |
| Portal experiences | Not implemented beyond the authenticated role shell. |

See [roadmap](IMPLEMENTATION_ROADMAP.md), [technical debt](../quality/TECHNICAL_DEBT.md), and [limitations](../quality/KNOWN_LIMITATIONS.md).
