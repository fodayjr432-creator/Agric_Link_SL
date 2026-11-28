# Business workflows

These flows describe Django backend behavior. Frontend workflow pages and browser E2E are not implemented yet.

## Buyer order to delivery and confirmation

```mermaid
sequenceDiagram
 actor Buyer
 participant API as Django API
 participant DB as PostgreSQL
 actor Farmer
 actor Admin
 actor Transporter
 Buyer->>API: Browse listing and create order
 API->>DB: Lock listings, validate and reserve stock
 Farmer->>API: Accept or reject own order item
 Buyer->>API: Simulate payment and hold escrow
 Buyer->>API: Request delivery for paid order
 Admin->>API: Assign transporter
 Transporter->>API: Update assigned delivery milestones
 Buyer->>API: Confirm delivered order
 API->>DB: Apply completion and escrow release rules
```

Required release acceptance: buyer places an API-backed order and checks backend total/stock reservation; farmer accepts; buyer simulates payment and hold; buyer requests delivery; admin assigns; assigned transporter advances valid milestones; premature release is rejected without state change; owning buyer confirms; order/payment become completed/released; another buyer cannot read or mutate those records. Run only against isolated disposable backend/test DB. It is a future acceptance test, not current coverage.

## Inventory and state rules

Order creation locks listing rows in stable primary-key order, aggregates repeated lines, validates stock, deducts inventory and creates totals/items transactionally. Do not reimplement in UI. Order, payment and delivery transitions are backend-owned (`backend/core/constants.py`); there is no generic order-status endpoint. Escrow release requires persisted delivery and buyer confirmation. Only admins assign; assigned transporters advance milestones.
