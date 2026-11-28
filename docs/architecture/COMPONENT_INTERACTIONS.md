# Component interactions

## Runtime request path

```mermaid
sequenceDiagram
 actor User
 participant Browser
 participant App as Next.js App Router
 participant BFF as Next.js Route Handler
 participant Client as Django API client
 participant Django
 participant DB as PostgreSQL
 User->>Browser: Interact with UI
 Browser->>BFF: Same-origin API request
 BFF->>BFF: Check allowlist, method, origin/body
 BFF->>Client: Attach server-held access JWT when required
 Client->>Django: HTTP JSON request
 Django->>Django: Authenticate, authorize, validate, execute service
 Django->>DB: ORM transaction/read/write
 DB-->>Django: Result
 Django-->>Client: JSON response
 Client-->>BFF: Normalized result/error
 BFF-->>Browser: JSON response, no JWT
```

## Boundaries

- App routes render frontend and handle browser-facing BFF calls.
- Central API utilities own server/client fetch conventions and error normalization.
- BFF policy allowlist is in `frontend/src/lib/api/path-policy.ts`.
- Django URL modules route into views; serializers validate/shape API data; services implement transactional use cases; models/migrations persist state.
- PostgreSQL is reachable by Django only. Prototype runs separately in process memory.

## Contract risks

Route existence does not prove response contract. Confirm each serializer/view, status and error payload before feature implementation. Global DRF pagination setting does not guarantee each custom view uses pagination. Deployment reverse-proxy headers must align with same-origin checks.
