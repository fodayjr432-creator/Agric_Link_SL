# API integration

Browser API utilities call the same-origin Next BFF, not Django directly. The catch-all BFF applies `src/lib/api/path-policy.ts` method/path allowlists, body-size handling and same-origin rules for mutations, then forwards to server-only `DJANGO_API_BASE_URL`. Authenticated forwarding reads the HttpOnly access cookie and adds the bearer token. Django remains responsible for role, ownership, validation and state transitions.

## Phase 3.3 endpoints used

| Frontend route | Django endpoint | Verified behavior |
|---|---|---|
| `POST /api/auth/login` | `POST /api/auth/login/` | `{ username, password }` → `{ user, tokens }`; invalid credentials `401`. |
| `POST /api/auth/register` | `POST /api/auth/register/` | `username`, `email`, `password`, `role`, `phone`, `full_name`, `district` → `201 { user, tokens }`; field errors `400`. |
| `GET /api/auth/session` | `GET /api/auth/profile/` | Returns the authenticated user; `401` clears the cookie. |
| `POST /api/auth/logout` | none | Clears the local cookie only. |
| `POST /api/bff/farmers/profile` | `POST /api/farmers/profile/` | `farm_location` required; size/community optional; updates the auto-created profile. |
| `GET /api/bff/farmers/profile/me` | `GET /api/farmers/profile/me/` | Loads the current farmer profile. |
| `POST /api/bff/buyers/profile` | `POST /api/buyers/profile/` | `buyer_type` individual/business; business name required by the frontend for business buyers. |
| `GET /api/bff/buyers/profile/me` | `GET /api/buyers/profile/me/` | Loads the current buyer profile. |

The BFF registration handler returns `{ user }` and, on validation failure, `{ error, fields }`. It never returns access or refresh tokens. The login handler returns `{ user }` or `{ error }`.

## Error handling

`src/lib/api/errors.ts` normalizes top-level messages and field errors. Forms use field errors for API validation and a root alert for non-field failures. A `401` from a protected BFF call redirects to the expired-session login experience. Requests are not retried automatically.

## Allowlist and security

The allowlist is not authorization. It only limits which verified Django routes the BFF will forward. Same-origin checks apply to mutations, bodies are bounded, and tokens remain server-side. Deployment proxy/host trust and backend refresh/revocation remain outside this frontend phase.