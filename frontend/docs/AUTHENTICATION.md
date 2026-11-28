# Frontend authentication

## Architecture

Browser requests stay same-origin. The Next.js BFF forwards allowlisted requests to Django with the access JWT read from an HttpOnly cookie. Django remains authoritative for authentication, role, ownership, validation and business rules. The browser never receives access or refresh tokens.

## BFF routes

- `POST /api/auth/login`: validates same-origin JSON, calls Django `/api/auth/login/`, checks the access-token `exp`, sets the HttpOnly access cookie and returns `{ user }`.
- `POST /api/auth/register`: validates same-origin JSON and the farmer/buyer role allowlist, calls Django `/api/auth/register/`, sets the HttpOnly access cookie and returns `{ user }` plus field-level validation errors when Django rejects the payload. Administrator registration is rejected by the BFF and by Django.
- `GET /api/auth/session`: calls Django `/api/auth/profile/` with the cookie token. A `401` clears the cookie.
- `POST /api/auth/logout`: clears the local access cookie only.
- `/api/bff/[...segments]`: existing allowlist, body limit and same-origin mutation checks. A `401` from Django clears the cookie.

## Session cookie

The access cookie is `HttpOnly`, `SameSite=Lax`, `path=/`, `Secure` in production, and uses the `__Host-` prefix in production. Its lifetime is derived from the JWT `exp` claim. No JWT is written to `localStorage`, `sessionStorage`, URLs or browser-readable responses.

## Login and registration

Login uses the actual Django `username` field, not email. Registration requires `username`, `email`, `password`, `role` (`farmer` or `buyer`), `phone`, `full_name` and `district`. Password confirmation is a frontend-only check; Django enforces a minimum length of six characters.

Successful registration returns the user and role. The client sends farmers to `/onboarding/farmer` and buyers to `/onboarding/buyer?welcome=1`. The backend automatically creates a blank role profile through `accounts.signals`; onboarding therefore updates the existing profile through the profile POST endpoints, which use `update_or_create`.

## Role routing and protected pages

`src/lib/auth/profile-server.ts` reads the cookie, verifies the user through Django and loads the farmer/buyer profile when applicable. Server-side layouts/pages use this context:

- Unauthenticated or expired sessions are redirected to `/login`.
- A user cannot access another role's dashboard.
- Farmer profiles without `farm_location` and business buyer profiles without `business_name` are sent to onboarding.
- Complete farmer/buyer profiles proceed to their role dashboard.
- Unknown roles and unsupported routes fail safely.

These checks are UX routing only. Django permissions remain the security boundary.

## Logout and expiry

Logout clears the browser cookie and client state, then redirects to `/login?reason=loggedOut`. It does not revoke the JWT because Django has no verified revocation endpoint.

When Django returns `401`, the BFF/session route clears the cookie and the UI redirects to `/login?reason=expired`. The login page clears any stale cookie through the session route. There is no refresh request and no automatic retry loop.

## Known limitations

- No backend refresh, revocation or logout endpoint exists.
- No authentication throttling is configured in the inspected Django settings.
- BFF same-origin checks depend on deployment proxy/host headers.
- Transporter onboarding is intentionally not implemented because the backend serializer marks `operating_locations` optional while the service requires it, and zero capacity can pass serializer validation but fail in the service.