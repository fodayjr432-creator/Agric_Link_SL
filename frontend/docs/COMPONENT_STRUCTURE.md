# Component structure

- `src/app/`: root route, layouts, error/loading boundaries, auth pages, onboarding pages, protected role dashboard and auth/BFF handlers.
- `src/components/ui/`: reusable primitive UI components.
- `src/components/layout/`: portal shell and navigation surface.
- `src/components/shared/`: common data, form and feedback components.
- `src/features/auth/`: authentication forms, auth shell, password field, logout action and dashboard frame.
- `src/lib/api/`: browser/server clients, error normalization, BFF allowlist and bounded-body helper.
- `src/lib/auth/`: cookie/session helpers, server auth context, role routing and validation schemas.
- `src/config/`: role navigation.
- `src/types/`: auth and profile types.
- `src/test/`: test setup; colocated tests cover forms, routing, BFF registration and session behavior.

Keep server-only modules/imports out of client bundles. Feature-local auth UI reuses shared primitives; Django remains the authorization authority.