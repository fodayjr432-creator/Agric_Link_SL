# Technical debt register

| ID | Priority | Debt | Impact / next action |
|---|---|---|---|
| TD-01 | High | No refresh/revocation/logout API for BFF session | Cookie logout cannot revoke JWT. Design backend lifecycle before production authentication. |
| TD-02 | High | No configured DRF throttling | Public auth endpoints need rate limits and abuse visibility. |
| TD-03 | High | No E2E buyer workflow | Add release-gate flow with isolated disposable DB and cross-user access assertions. |
| TD-04 | High | Production Supabase/deployment operations unknown | Verify migrations, backups/restore, access policy and service configuration separately. |
| TD-05 | Medium | API contract documentation incomplete | Record serializer shapes, errors, pagination and query behavior as features are implemented. |
| TD-06 | Medium | Admin product/payment operations missing | Frontend admin scope depends on backend API work. |
| TD-07 | Medium | Business role/permissions undefined | Model authorization and workflows before a separate business portal. |
| TD-08 | Medium | No reported browser E2E/accessibility suite | Add when portals are implemented. |
| TD-09 | Low | Deployment headers/CSRF/CORS/proxy trust need environment-specific validation | Document and verify actual topology. |
| TD-10 | Low | Operational monitoring and incident runbook not established | Add before production release. |

Priorities are engineering recommendations based on reviewed source and project context, not results of a formal penetration test.
