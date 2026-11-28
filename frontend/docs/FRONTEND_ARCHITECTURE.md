# Frontend architecture

Next.js App Router, React, TypeScript and Tailwind CSS v4 form one frontend codebase. Shared foundation is in `src/app`, `src/components`, `src/lib`, `src/config`, `src/types`; Phase 3.3 authentication UI lives in `src/features/auth`.

Django remains the source of truth and database access is server-side only through Django. The BFF keeps access tokens in an HttpOnly cookie and forwards allowlisted requests. Server-side auth context and role layouts provide route protection, but Django permissions remain authoritative.

Current scope is Phase 3.3: login, farmer/buyer registration, farmer/buyer onboarding, protected role shells, logout and expired-session UX. Transporter onboarding is deferred because of a verified backend contract inconsistency. Disabled sidebar entries remain scaffolding; business authorization is not a separate backend role.