# Frontend testing

Vitest uses jsdom, React Testing Library and the shared setup in `src/test/setup.ts`. The setup cleans up rendered trees after each test. `npm test` runs the suite once; `npm run test:watch` is available for local work.

## Phase 3.3 coverage

- Login: valid submit, invalid credentials, missing fields, loading/duplicate prevention, expired/signed-out messages.
- Registration: farmer and buyer submission, missing fields, invalid email, password mismatch, duplicate-email field errors, no administrator option.
- Onboarding: farmer and buyer profile submission, backend validation failure, redirect after success.
- Routing: role recognition, role-dashboard access, profile completion and destination selection.
- BFF registration: HttpOnly cookie, token exclusion from browser response, field errors, administrator rejection, cross-origin rejection.
- Session client: `401` treated as signed out, valid user returned, non-auth failures surfaced.
- Cookie safeguards: HttpOnly/SameSite/path options and immediate cookie clearing.

## Verification results

Latest Phase 3.3 run: 42 tests passed across 11 files; `npm run typecheck`, `npm run lint` and `npm run build` passed. Tests use mocks only for isolated frontend units. They do not prove live Django/Supabase integration.

## Not covered

There is no browser E2E framework or live backend integration suite in this phase. Buyer order-to-delivery-to-confirmation remains a release gate once portal screens exist. Accessibility, keyboard and responsive behavior should be expanded with each portal phase.