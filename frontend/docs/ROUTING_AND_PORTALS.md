# Routing and portals

## Routes

- `/`: public foundation landing page with sign-in and registration links.
- `/login`: username/password login, expired-session and signed-out messages.
- `/register`: farmer/buyer registration only.
- `/onboarding/farmer`: farmer profile completion using the existing auto-created profile.
- `/onboarding/buyer`: buyer profile completion; `?welcome=1` is used immediately after registration.
- `/dashboard/[role]`: protected role dashboard shell for `administrator`, `farmer`, `buyer` and `transporter`.
- `/api/auth/login`, `/api/auth/register`, `/api/auth/session`, `/api/auth/logout`: BFF auth handlers.
- `/api/bff/[...segments]`: allowlisted Django forwarding.

## Protection

The role dashboard layout performs server-side checks through `getAuthContext()`:

1. No session or expired session redirects to login.
2. Invalid role segments return 404.
3. A verified user cannot open another role's dashboard.
4. Incomplete farmer/buyer profiles redirect to the matching onboarding page.
5. Complete profiles render the role shell.

Django remains authoritative for API permissions. Frontend route checks are not a security boundary.

## Transporter deferral

Transporter onboarding is not implemented. The transporter dashboard is a safe placeholder explaining the backend contract inconsistency. No transporter profile is submitted by the frontend.

## Navigation

`PortalShell` accepts optional header actions. The root page uses sign-in/create-account actions; authenticated dashboards use the user name and logout action. Disabled portal navigation entries remain scaffolding for later phases.