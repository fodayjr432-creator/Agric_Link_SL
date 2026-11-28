# Security review

## Confirmed controls

- Backend requires JWT authentication by default; object access is scoped in views/services per backend source/docs.
- Public registration does not grant administrator role.
- Production settings reject absent/placeholder secret and missing hosts; secure cookie/HTTPS/HSTS defaults apply outside DEBUG.
- BFF stores access token in HttpOnly cookie, checks same-origin on mutation routes, bounds request bodies and allowlists forwarded methods/path patterns.
- Django owns business authorization; stock reservation is transactional; delivery confirmation and escrow are state-gated.

## Findings by priority

### High priority before production

- **JWT revocation/refresh absent:** frontend clears cookie locally, but a stolen issued access token can remain valid until expiry. Backend exposes no logout/revocation/refresh endpoint for this BFF flow. Add a reviewed backend lifecycle and session UX.
- **Authentication throttling absent in inspected DRF settings:** rate limiting/abuse monitoring should be configured before public login/registration exposure.
- **Live infrastructure not assessed:** Supabase access policies, backup/restore, network/SSL configuration, Django proxy/CSRF/CORS/host deployment settings remain unverified. This is an assessment gap, not a confirmed misconfiguration.

### Medium priority

- **BFF origin trust depends on deployment headers:** `isSameOriginRequest` compares Origin with forwarded/host/protocol headers. Configure trusted proxy behavior and test deployed topology against spoofing/misconfiguration.
- **API contract ambiguity:** list pagination and marketplace filtering need verification; avoid UI assumptions.
- **Business role gap:** frontend business menu is not backed by separate authorization model.
- **No end-to-end authorization workflow coverage:** buyer cross-account isolation and premature escrow release need automated acceptance coverage.

### Lower priority / ongoing

- Add CSP and deployment-specific security headers review; inspect dependency audit results through normal maintenance process.
- Expand observability/audit retention and production incident procedures.

No actual secret values were read or included. No penetration test, database connection or live deployment validation was performed.
