# Known limitations

## Implemented system

- Terminal app is a separate in-memory prototype; it is not persistent and is not connected to Django.
- Payment outcomes and escrow are simulated. No Orange Money, Afrimoney or other provider is connected.
- Notifications are database records; no SMS/USSD gateway is present.
- Transport capacity validation is limited by available unit conversions per backend README; other units require manual dispatch review.

## Backend/API

- Roles currently include farmer, buyer, transporter and administrator; no distinct business/partner role.
- Backend does not expose token refresh/revocation/logout for current BFF flow.
- No authentication throttling appears in inspected DRF settings.
- Admin product management and payment monitoring APIs are not present in current route inventory.
- List/pagination/filter response behavior requires endpoint-level verification.

## Frontend

- Phase 3.3 implements farmer/buyer login, registration, profile completion, protected role shells, logout and expired-session UX.
- Transporter onboarding is deferred because the backend transporter profile contract is inconsistent.
- Portal business screens remain unimplemented; navigation entries are disabled scaffolding.
- No buyer lifecycle browser E2E test currently exists.

## Operations

- Supabase live catalog, migration state, access policies, backup/restore and deployment security were not inspected. They are unknown, not presumed absent.
- No test or database command was run during this documentation review.
