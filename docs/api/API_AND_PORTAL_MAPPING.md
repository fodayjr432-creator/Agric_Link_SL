# API and portal integration map

Route inventory from the checked-in Django URL configurations. Prefix all paths with `/api/`. This is not a substitute for checking each view, serializer and permission before implementing a screen.

| Area | Routes | Portal / access intent |
|---|---|---|
| Auth/accounts | `POST auth/register/`, `POST auth/login/`, `GET/PATCH auth/profile/`, `GET auth/users/`, `POST auth/users/{uuid}/deactivate/` | Public registration/login, account profile; admin user operations. |
| Profiles | `POST farmers/profile/`, profile `GET/PATCH .../me/`; matching buyer/transporter routes | Farmer, buyer, transporter onboarding/profile. |
| Buyer utilities | `GET buyers/orders/`, `GET buyers/search/` | Buyer history/search; confirm exact response and search exposure. |
| Transporter | `PATCH transporters/availability/`, `GET transporters/available/` | Transporter availability; trusted dispatch candidate list. |
| Listings | `POST products/listings/`, `GET .../available/`, `GET .../mine/`, `GET/PATCH/DELETE .../{uuid}/` | Farmer listing management. |
| Marketplace | `GET marketplace/listings/`, `GET .../{uuid}/` | Public browse/detail. |
| Orders | `POST orders/`, `GET orders/mine/`, `GET orders/farmer/`, `GET orders/all/`, `GET orders/{uuid}/`, item accept/reject POST, cancel POST | Buyer, farmer; all-orders admin. |
| Payments | `POST payments/`, `GET payments/{uuid}/`, `GET payments/order/{uuid}/`, POST simulate/hold/release/refund | Owner-scoped simulated buyer payment/escrow. No real provider. |
| Deliveries | `POST deliveries/`, GET detail/order/transporter/pending-assignment; POST assign, pickup, collected, in-transit, delivered, failed, cancel, confirm | Buyer, admin assignment, assigned transporter, buyer confirmation. Clarify pending-assignment exposure. |
| Market prices | POST base route; GET list/product/location/compare/average | Farmer/admin write, public reads. |
| Notifications/audit | GET notifications, PATCH read, POST send, GET activity-logs | User-owned notifications; admin send/audit. |
| Reports | `GET reports/` | Administrator. |

Frontend BFF allowlist is in `frontend/src/lib/api/path-policy.ts` and mirrors routes/methods; it is not authorization. Django permissions and service checks remain authoritative.

## Gaps to resolve

No distinct business role; buyer `buyer_type=business` is only a classification. No refresh/revocation/logout endpoint, no configured authentication throttling, and no admin listing/payment-monitoring API. Frontend says list responses are bare arrays despite global pagination settings; confirm contracts endpoint-by-endpoint. Verify combined marketplace filters. No portal screens exist yet.
