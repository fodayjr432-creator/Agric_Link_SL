# Backend API reference

All URL patterns below come from app `urls.py`, mounted under `/api/`. This index does not specify request/response schema; inspect corresponding serializer/view and test before client integration.

| App | Endpoints |
|---|---|
| Accounts | register, login, profile, admin user list/deactivate |
| Farmer | profile create/me |
| Buyer | profile create/me, orders, search |
| Transporter | profile create/me, availability, available list |
| Products | create, available, mine, detail/update/delete |
| Marketplace | public listing list/detail |
| Orders | create, mine, farmer, all, detail, item accept/reject, cancel |
| Payments | initiate, detail, by order, simulate, hold, release, refund |
| Deliveries | create, assign, pickup, collected, transit, delivered, failed, cancel, confirm, detail, by order/transporter, pending assignment |
| Market prices | record, list, product/location/compare/average queries |
| Notifications | own list, mark read, admin send, activity log |
| Reports | report endpoint |

See [complete portal mapping](../../docs/api/API_AND_PORTAL_MAPPING.md). Default DRF pagination setting exists, but current frontend documentation reports bare-array list responses. Confirm individual custom views. Errors, filtering and status codes should be captured with implementation contracts.
