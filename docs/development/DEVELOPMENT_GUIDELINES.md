# Development guidelines

- Preserve application boundaries: prototype is separate, Django is the persistence/business authority, frontend uses the BFF.
- Do not connect browser code to PostgreSQL/Supabase or duplicate authorization/business transitions in the UI.
- Verify routes, permissions, serializers and error formats before adding a feature; update API mapping and BFF allowlist together only after verification.
- Keep credentials in ignored environment files or managed secret stores; never log or document secret values.
- Do not run migrations/tests against production/intended data. Confirm a dedicated disposable PostgreSQL test DB first.
- Keep payment wording explicit that outcomes are simulated.
- Add unit/integration tests with each change. Buyer order-to-delivery-to-confirmation is a release gate.
- Prefer shared accessible components, labeled controls, keyboard navigation, visible focus, and responsive layouts.
- Update relevant docs when APIs, roles, schema, configuration or workflow behavior changes.
