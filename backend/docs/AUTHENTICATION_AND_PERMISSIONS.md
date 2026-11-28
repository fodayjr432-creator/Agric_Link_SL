# Authentication and permissions

Backend uses a custom `accounts.User`, Django password hashing machinery and SimpleJWT bearer authentication. Settings configure JWT access/refresh lifetimes via environment variables (defaults 60 minutes/7 days). API clients send `Authorization: Bearer <access>`. DRF default permission is authenticated; public routes explicitly opt out.

Roles defined in core constants: farmer, buyer, transporter, administrator. Public registration permits farmer/buyer/transporter; admin account creation is trusted Django admin provisioning. Buyer `business` profile type is not a separate role. Role cannot be changed through profile update per backend README.

Views and services apply role and ownership checks to protected records; frontend role routing is not a trust boundary. See app permission classes and service checks for endpoint-level authority. Cross-user lookups generally return 404 per backend documentation.

JWT lifecycle limitation: current frontend uses access token only. No Django refresh, token blacklist/revocation or logout endpoint is configured for the BFF. Clearing cookie is local client logout, not invalidation of a copied JWT. Add expiry/revocation and throttling work before public production authentication.
