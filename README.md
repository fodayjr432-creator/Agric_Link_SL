# AgriLink SL – Terminal-Based Agricultural Marketplace Prototype

## What AgriLink SL Is

AgriLink SL is a proposed digital agricultural marketplace designed to connect smallholder farmers directly with buyers, transporters, and other agricultural stakeholders in Sierra Leone. The platform removes intermediaries, provides reliable market price information, and enables direct farmer-to-buyer transactions with coordinated logistics and simulated escrow payments.

## Problem It Solves

- Farmers' dependence on intermediaries
- Limited access to reliable agricultural market prices
- Difficulty connecting farmers directly with buyers
- Transportation and produce delivery challenges
- Produce spoilage caused by delays and inadequate storage
- Payment and transaction trust issues
- Limited digital access among rural farmers

## System Objectives

Provide a functional terminal-based prototype demonstrating the complete business logic of the AgriLink SL marketplace before progressing to PostgreSQL, Django REST Framework, and React/Next.js. Every module performs real operations with validation, business rules, calculations, and entity relationships.

## Technology Used

- **Language:** Python 3.11 (standard library only — no third-party runtime dependencies)
- **Testing:** pytest
- **Data store (prototype):** Organised in-memory repository (records do not survive restarts)
- **Intended production stack:** Python/Django REST Framework, PostgreSQL, React/Next.js

## Project Architecture

The prototype follows a modular, object-oriented architecture with clear separation of responsibilities:

```
AgriLink-SL/
├── prototype/
│   ├── main.py                  # Application entry point
│   ├── config.py                # Constants, statuses, transitions, ID generation
│   ├── models/                  # Domain entities (data + behaviour)
│   │   ├── base.py, user.py, product.py, order.py
│   │   ├── payment.py, delivery.py, market_price.py, notification.py
│   ├── services/                # Business logic per module
│   │   ├── authentication_service.py, farmer_service.py, buyer_service.py
│   │   ├── transporter_service.py, marketplace_service.py, order_service.py
│   │   ├── payment_service.py, delivery_service.py, market_price_service.py
│   │   ├── notification_service.py, reporting_service.py
│   ├── repositories/            # Storage-agnostic data access
│   │   ├── base_repository.py, user_repository.py, product_repository.py
│   │   ├── order_repository.py, payment_repository.py, delivery_repository.py
│   ├── validation/              # Field validators + central business rules
│   │   ├── validators.py, business_rules.py
│   ├── storage/                 # In-memory prototype data store
│   │   └── prototype_storage.py
│   ├── ui/                      # Terminal menus (role-based)
│   │   ├── main_menu.py, helpers.py
│   └── tests/                   # Automated test suite
├── backend/                     # Future Django REST backend
├── frontend/                    # Future React/Next.js frontend
├── database/                    # Future PostgreSQL schema/migrations
├── docs/
├── requirements.txt
├── .gitignore
└── README.md
```

## Module Overview

| Module | Responsibility |
|--------|----------------|
| User & Role Management | Registration, authentication, roles, profiles, deactivation, permissions |
| Farmer Management | Farmer profiles, produce listings, stock management, farmer orders |
| Buyer Management | Buyer profiles (individual/business), order history |
| Transporter Management | Transporter profiles, vehicle capacity, availability, deliveries |
| Agricultural Product Management | Create/update/deactivate listings, inventory validation |
| Marketplace | Browse, search, filter listings (reads from farmer listings) |
| Order Management | Full order lifecycle, totals, stock deduction, status transitions |
| Payment Management | Simulated payments, escrow hold/release, duplicate prevention |
| Delivery & Logistics | Delivery requests, transporter assignment, capacity, status tracking |
| Market Price Intelligence | Record, compare, average market prices (test data) |
| Notification Management | Internal notifications, activity logging |
| Administration & Reports | Admin views, operational reports from actual records |

## Business Rules (Mandatory)

1. Every user has a unique identifier and an authorised role.
2. Only farmers can create produce listings.
3. Only buyers can place orders.
4. Buyers cannot order unavailable products.
5. Buyers cannot order quantities exceeding available stock.
6. Order totals are calculated automatically.
7. Every order references a valid buyer; every item references a valid listing.
8. Only the owning farmer can accept/reject their order items.
9. Payments reference valid orders and cannot be processed twice.
10. Delivery records reference valid orders.
11. Only suitable, available transporters receive assignments.
12. Escrow release requires delivery confirmation.
13. Cancelled/rejected orders must not proceed through fulfilment.
14. Every important operation generates an activity record.

## Order Status Lifecycle

`Pending → Accepted → Payment Pending → Paid → Processing → Ready for Collection → In Transit → Delivered → Completed`

Exceptions: `Cancelled`, `Rejected`, `Disputed`. Invalid transitions are blocked.

## Payment / Escrow Lifecycle (Simulated)

`Pending → Successful → Held (escrow) → Released (after delivery confirmation)`

This is a business-process simulation only. No real money is held or transferred. No mobile-money PINs or credentials are stored.

## Prototype Data-Storage Limitation

The prototype uses an **in-memory data store**. Records exist only while the application is running and are lost on restart. This is intentional for this stage. Repositories are abstracted so they can be replaced with PostgreSQL-backed implementations later. **Do not treat this as a production database.** SQLite is not used as a substitute for PostgreSQL.

## Installation

1. Ensure Python 3.11+ is installed.
2. Clone or copy the project into `Agric_Link_SL/`.
3. (Optional) Create a virtual environment:
   ```
   python -m venv .venv
   .venv\Scripts\activate
   ```
4. Install dependencies (only `pytest` for tests):
   ```
   pip install -r requirements.txt
   ```

## How to Run the Terminal Application

From the project root:

```
python prototype/main.py
```

You will see the main menu:

```
AGRILINK SL - AGRICULTURAL MARKETPLACE

1. User Management
2. Farmer Management
3. Buyer Management
4. Transporter Management
5. Agricultural Product Management
6. Browse Marketplace
7. Order Management
8. Payment Management
9. Delivery and Logistics
10. Market Price Intelligence
11. Notifications
12. Administration and Reports
0. Exit
```

## How to Authenticate and Navigate

1. Run the app and choose **1. Register** to create an account with a role (Farmer, Buyer, Transporter, Administrator).
2. Choose **2. Login** with your username and password.
3. After login, a role-specific menu appears:
   - **Farmer:** profile, listings, view/accept/reject orders
   - **Buyer:** profile, browse marketplace, place orders, payments, order history
   - **Transporter:** profile, availability, assigned deliveries, status updates
   - **Administrator:** view all users/listings/orders/payments/deliveries, reports, activity logs
4. Select **0. Logout** to return to the auth menu, or **0. Exit** to quit.

The application validates all input and displays informative error messages for invalid options, non-numeric input, negative quantities, invalid prices, nonexistent references, and unauthorised operations.

## Testing

Run the automated test suite from the project root:

```
python -m pytest prototype/tests/
```

The suite includes:
- Unit tests per module (registration, auth, farmer, buyer, transporter, marketplace, order, payment, delivery, market price, reporting)
- Integration test demonstrating the complete 14-step farmer-to-buyer transaction workflow
- Failure-scenario tests (insufficient stock, invalid permissions, failed payments, cancelled orders)

Expected result: all tests pass.

## Known Limitations

- Data is held in memory only; records do not survive application restarts.
- Payments are simulated; no real mobile-money provider integration.
- Notifications are stored and displayed in the terminal only; no SMS/USSD gateway.
- No graphical user interface; this is a terminal prototype only.
- Password hashing is a prototype simulation, not production-grade cryptography.

## Planned Integration

The business-logic layer is designed for straightforward transition to the next engineering stages:

- **Models** → Django models mapped to PostgreSQL tables.
- **Repositories** → Replace in-memory storage with PostgreSQL-backed implementations (psycopg2/SQLAlchemy or Django ORM).
- **Services** → Map to Django REST Framework viewsets/services behind REST APIs.
- **UI menus** → Replaced by React/Next.js frontend consuming the REST API.
- Future additions: mobile-money integration (Orange Money/AfriMoney), SMS/USSD, cloud deployment.
# Agric_Link_SL
