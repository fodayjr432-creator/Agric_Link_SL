# Backend security

Controls observed in source/docs: JWT authentication; authenticated DRF default; role and owner checks in views/services; public role-constrained registration; production secret/host checks; HTTPS redirect, secure cookies and HSTS defaults in non-debug mode; transactional inventory reservation and constraints; delivery confirmation/escrow state gates.

Gaps/review needs: refresh/revocation/logout, login throttling, deployment-specific CORS/CSRF/proxy/host validation, monitoring/incident response, verified Supabase policies/backups and endpoint contract/schema documentation. These are recommendations or unknowns; live infra was not inspected. Avoid exposing credentials, tokens or personally identifiable records in logs.

Payments are simulated. Do not represent payment endpoints as safe for real money or connect providers without separate design and security review. See [security review](../../docs/quality/SECURITY_REVIEW.md).
