# Architecture decisions

## ADR-001: Django owns persistence and domain authorization

**Status:** Current. **Evidence:** Django app structure, models, services, serializers and permissions. PostgreSQL credentials are read by Django settings. The frontend proxies API requests through Next.js. This avoids a second browser-facing database access path and keeps stock/payment/delivery state changes in backend transactions.

## ADR-002: Keep the terminal prototype separate

**Status:** Current. It is an in-memory Python application with its own tests and no shared persistence integration documented. Retain it as a prototype/reference; do not present it as a production client or alter it during frontend work.

## ADR-003: Next.js BFF and HttpOnly access cookie

**Status:** Foundation implemented. Browser calls same-origin Next route handlers; a path/method allowlist restricts forwarding. Access JWT is stored HttpOnly and attached server-side. Mutations perform same-origin checks and body limits. This reduces token exposure to browser scripts; it does not revoke a JWT and does not replace Django permissions.

## ADR-004: PostgreSQL as backend database

**Status:** Current configuration. SQLite is unsupported; settings require PostgreSQL environment values. Supabase is the hosted service per project context. Live schema/operations were not inspected, so no claim is made about hosted-specific objects or controls.

## ADR-005: Payment workflow remains simulated

**Status:** Current. Payment simulation preserves workflow testing without claiming money movement. No provider integration or callbacks are present. Any real provider integration needs a separate design, security review and authorization.

## ADR-006: Portal features are delivered incrementally

**Status:** Planned. Shared shell/UI precedes role-specific features. Navigation items remain disabled until supported screens are implemented. No portal menu implies backend capability.
