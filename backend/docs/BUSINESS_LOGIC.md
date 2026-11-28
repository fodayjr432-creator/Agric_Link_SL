# Backend business logic

`core/constants.py` defines roles, categories/units and order/payment/delivery status transitions. Domain services under apps coordinate validation and state changes; serializers and views provide API boundary behavior.

## Inventory and orders

Order creation locks relevant listing rows in stable primary-key order, aggregates repeated cart lines, checks active status and stock, deducts inventory and writes order/items/totals within a transaction. Stock is not reserved by frontend calculations. Order items persist unit price at order time. Check constraints protect positive quantities and nonnegative amounts.

## Payment and delivery

Payment records simulate outcomes and escrow states; no provider callbacks or real transfer exist. Each order has at most one payment. Delivery is one-to-one with order; buyer creates delivery only after payment, administrator assigns transporter, and assigned transporter updates milestones. Buyer confirmation follows a persisted delivered state. Release requires delivery confirmation. There is no generic order status endpoint; operations move state through services.

For precise allowed transitions use core constants, service code and tests. Client must handle rejected transitions and use backend-returned state.
