"""Main menu and application entry point wiring."""

from services.authentication_service import AuthenticationService
from services.farmer_service import FarmerService
from services.buyer_service import BuyerService
from services.transporter_service import TransporterService
from services.marketplace_service import MarketplaceService
from services.order_service import OrderService
from services.payment_service import PaymentService
from services.delivery_service import DeliveryService
from services.market_price_service import MarketPriceService
from services.notification_service import NotificationService
from services.reporting_service import ReportingService
from repositories.user_repository import UserRepository
from repositories.product_repository import ListingRepository
from repositories.order_repository import OrderRepository
from repositories.payment_repository import PaymentRepository
from repositories.delivery_repository import DeliveryRepository
from repositories.base_repository import BaseRepository
from models.market_price import MarketPrice
from models.notification import Notification, ActivityLog
from validation.business_rules import BusinessRules
from ui.helpers import header, prompt, prompt_choice, confirm, press_enter, prompt_int, prompt_float, prompt_non_empty


class AgriLinkApp:
    def __init__(self):
        # Repositories
        self.user_repo = UserRepository()
        self.listing_repo = ListingRepository()
        self.order_repo = OrderRepository()
        self.payment_repo = PaymentRepository()
        self.delivery_repo = DeliveryRepository()
        self.market_price_repo = BaseRepository(MarketPrice)
        self.notif_repo = BaseRepository(Notification)
        self.activity_repo = BaseRepository(ActivityLog)

        # Business rules
        self.rules = BusinessRules(
            self.user_repo, self.listing_repo, self.order_repo, self.payment_repo
        )

        # Services
        self.auth_service = AuthenticationService(self.user_repo, self.rules)
        self.farmer_service = FarmerService(self.user_repo, self.listing_repo, self.rules)
        self.buyer_service = BuyerService(self.user_repo, self.order_repo, self.rules)
        self.transporter_service = TransporterService(self.user_repo, self.rules)
        self.marketplace_service = MarketplaceService(self.listing_repo, self.user_repo)
        self.order_service = OrderService(
            self.order_repo, self.listing_repo, self.user_repo, self.rules
        )
        self.payment_service = PaymentService(self.payment_repo, self.order_repo, self.rules)
        self.delivery_service = DeliveryService(
            self.delivery_repo, self.user_repo, self.order_repo, self.rules
        )
        self.market_price_service = MarketPriceService(self.market_price_repo)
        self.notification_service = NotificationService(self.notif_repo, self.activity_repo)
        self.reporting_service = ReportingService(
            self.user_repo, self.listing_repo, self.order_repo,
            self.payment_repo, self.notification_service,
        )

        self.current_user = None

    def run(self):
        while True:
            if self.current_user is None:
                self._show_auth_menu()
            else:
                self._show_role_menu()

    # ---------------- Auth menu ----------------
    def _show_auth_menu(self):
        header("AGRILINK SL - AGRICULTURAL MARKETPLACE")
        print("1. Register")
        print("2. Login")
        print("0. Exit")
        choice = prompt("Select an option: ")
        if choice == "1":
            self._register()
        elif choice == "2":
            self._login()
        elif choice == "0":
            print("Thank you for using AgriLink SL. Goodbye!")
            raise SystemExit
        else:
            print("Error: invalid option.")
            press_enter()

    def _register(self):
        header("REGISTER NEW USER")
        username = prompt_non_empty("Username: ")
        email = prompt_non_empty("Email: ")
        password = prompt_non_empty("Password: ")
        print("Roles: 1. Farmer  2. Buyer  3. Transporter  4. Administrator")
        role_choice = prompt("Select role (1-4): ")
        role_map = {"1": "farmer", "2": "buyer", "3": "transporter", "4": "administrator"}
        role = role_map.get(role_choice)
        if role is None:
            print("Error: invalid role.")
            press_enter()
            return
        phone = prompt_non_empty("Phone: ")
        full_name = prompt_non_empty("Full name: ")
        district = prompt_non_empty("District: ")
        try:
            user = self.auth_service.register(
                username, email, password, role, phone, full_name, district
            )
            print(f"Registration successful! Welcome, {user.full_name} ({user.role}).")
            self.notification_service.notify(
                user.id, f"Welcome to AgriLink SL, {user.full_name}. Your account ({user.role}) is active.", "welcome"
            )
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    def _login(self):
        header("LOGIN")
        username = prompt_non_empty("Username: ")
        password = prompt_non_empty("Password: ")
        user = self.auth_service.authenticate(username, password)
        if user is None:
            print("Error: invalid username or password, or account is deactivated.")
        else:
            self.current_user = user
            print(f"Login successful. Welcome, {user.full_name} ({user.role}).")
        press_enter()

    # ---------------- Role menus ----------------
    def _show_role_menu(self):
        user = self.current_user
        if user.is_farmer():
            self._farmer_menu()
        elif user.is_buyer():
            self._buyer_menu()
        elif user.is_transporter():
            self._transporter_menu()
        elif user.is_admin():
            self._admin_menu()
        else:
            print("Error: unknown role.")
            self.current_user = None

    def _logout(self):
        self.current_user = None
        print("Logged out.")

    # ---------------- Farmer menu ----------------
    def _farmer_menu(self):
        while self.current_user and self.current_user.is_farmer():
            user = self.current_user
            header(f"FARMER MENU - {user.full_name}")
            print("1. View Profile")
            print("2. Create/Update Farmer Profile")
            print("3. Create Product Listing")
            print("4. View My Listings")
            print("5. Update Product Listing")
            print("6. Deactivate Product Listing")
            print("7. View My Orders")
            print("8. Accept Order Item")
            print("9. Reject Order Item")
            print("0. Logout")
            choice = prompt("Select an option: ")
            if choice == "1":
                self._farmer_view_profile()
            elif choice == "2":
                self._farmer_create_profile()
            elif choice == "3":
                self._farmer_create_listing()
            elif choice == "4":
                self._farmer_view_listings()
            elif choice == "5":
                self._farmer_update_listing()
            elif choice == "6":
                self._farmer_deactivate_listing()
            elif choice == "7":
                self._farmer_view_orders()
            elif choice == "8":
                self._farmer_accept_item()
            elif choice == "9":
                self._farmer_reject_item()
            elif choice == "0":
                self._logout()
            else:
                print("Error: invalid option.")
                press_enter()

    def _farmer_view_profile(self):
        profile = self.farmer_service.get_profile(self.current_user.id)
        if profile is None:
            print("No farmer profile found.")
        else:
            print(f"Farm Location: {profile.farm_location}")
            print(f"Farm Size: {profile.farm_size_hectares} ha")
            print(f"Community: {profile.community}")
        press_enter()

    def _farmer_create_profile(self):
        farm_location = prompt_non_empty("Farm location: ")
        community = prompt_non_empty("Community: ")
        size_in = prompt("Farm size (hectares) [optional]: ")
        size = float(size_in) if size_in else None
        try:
            self.farmer_service.create_profile(
                self.current_user.id, farm_location, size, community
            )
            print("Farmer profile created.")
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    def _farmer_create_listing(self):
        header("CREATE PRODUCT LISTING")
        print("Categories: Grains, Tubers, Vegetables, Fruits, Legumes, Livestock, Poultry, Fish, Oil Palm, Cocoa, Coffee, Other")
        product_name = prompt_non_empty("Product name: ")
        category = prompt_non_empty("Category: ")
        quantity = prompt_float("Quantity available: ")
        print("Units: bags, kilograms, tonnes, crates")
        unit = prompt_non_empty("Unit: ")
        price = prompt_float("Price per unit (SLE): ")
        description = prompt_non_empty("Description: ")
        collection_location = prompt_non_empty("Collection location: ")
        try:
            listing = self.farmer_service.create_listing(
                self.current_user.id, product_name, category, quantity,
                unit, price, description, collection_location
            )
            print(f"Listing created successfully (ID: {listing.id}).")
            self.notification_service.notify(
                self.current_user.id,
                f"New listing created: {product_name}",
                "listing",
            )
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    def _farmer_view_listings(self):
        listings = self.farmer_service.get_listings_by_farmer(self.current_user.id)
        if not listings:
            print("No listings found.")
        for l in listings:
            print(f"ID: {l.id} | {l.product_name} | {l.category} | {l.quantity_available} {l.unit} | {l.price_per_unit} SLE | {'Active' if l.is_active else 'Inactive'}")
        press_enter()

    def _farmer_update_listing(self):
        listing_id = prompt_non_empty("Listing ID to update: ")
        listing = self.farmer_service.get_listing(listing_id)
        if listing is None or listing.farmer_id != self.current_user.id:
            print("Error: listing not found or not authorised.")
            press_enter()
            return
        product_name = prompt(f"Product name [{listing.product_name}]: ") or listing.product_name
        category = prompt(f"Category [{listing.category}]: ") or listing.category
        qty_in = prompt(f"Quantity [{listing.quantity_available}]: ")
        quantity = float(qty_in) if qty_in else listing.quantity_available
        unit = prompt(f"Unit [{listing.unit}]: ") or listing.unit
        price_in = prompt(f"Price per unit [{listing.price_per_unit}]: ")
        price = float(price_in) if price_in else listing.price_per_unit
        description = prompt(f"Description [{listing.description}]: ") or listing.description
        location = prompt(f"Collection location [{listing.collection_location}]: ") or listing.collection_location
        try:
            self.farmer_service.update_listing(
                listing_id, self.current_user.id, product_name, category,
                quantity, unit, price, description, location
            )
            print("Listing updated.")
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    def _farmer_deactivate_listing(self):
        listing_id = prompt_non_empty("Listing ID to deactivate: ")
        try:
            self.farmer_service.deactivate_listing(listing_id, self.current_user.id)
            print("Listing deactivated.")
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    def _farmer_view_orders(self):
        orders = self.order_service.get_orders_by_farmer(self.current_user.id)
        if not orders:
            print("No orders found.")
        for o in orders:
            print(f"Order {o.order_reference} | Buyer: {o.buyer_id} | Status: {o.status} | Total: {o.total_value} SLE")
        press_enter()

    def _farmer_accept_item(self):
        order_id = prompt_non_empty("Order ID: ")
        item_id = prompt_non_empty("Order Item ID: ")
        try:
            self.order_service.accept_order_item(order_id, item_id, self.current_user.id)
            print("Order item accepted.")
            self.notification_service.notify(
                self.current_user.id, f"Order item {item_id} accepted.", "order"
            )
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    def _farmer_reject_item(self):
        order_id = prompt_non_empty("Order ID: ")
        item_id = prompt_non_empty("Order Item ID: ")
        try:
            self.order_service.reject_order_item(order_id, item_id, self.current_user.id)
            print("Order item rejected.")
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    # ---------------- Buyer menu ----------------
    def _buyer_menu(self):
        while self.current_user and self.current_user.is_buyer():
            user = self.current_user
            header(f"BUYER MENU - {user.full_name}")
            print("1. View Profile")
            print("2. Create/Update Buyer Profile")
            print("3. Browse Marketplace")
            print("4. Place Order")
            print("5. View My Orders")
            print("6. Simulate Payment for Order")
            print("7. View Order History")
            print("0. Logout")
            choice = prompt("Select an option: ")
            if choice == "1":
                self._buyer_view_profile()
            elif choice == "2":
                self._buyer_create_profile()
            elif choice == "3":
                self._buyer_browse_marketplace()
            elif choice == "4":
                self._buyer_place_order()
            elif choice == "5":
                self._buyer_view_orders()
            elif choice == "6":
                self._buyer_simulate_payment()
            elif choice == "7":
                self._buyer_view_order_history()
            elif choice == "0":
                self._logout()
            else:
                print("Error: invalid option.")
                press_enter()

    def _buyer_view_profile(self):
        profile = self.buyer_service.get_profile(self.current_user.id)
        if profile is None:
            print("No buyer profile found.")
        else:
            print(f"Type: {profile.buyer_type}")
            print(f"Business: {profile.business_name or 'N/A'}")
        press_enter()

    def _buyer_create_profile(self):
        print("1. Individual  2. Business")
        btype = prompt("Buyer type (1-2): ")
        btype_map = {"1": "individual", "2": "business"}
        btype = btype_map.get(btype, "individual")
        business_name = None
        if btype == "business":
            business_name = prompt_non_empty("Business name: ")
        try:
            self.buyer_service.create_profile(self.current_user.id, btype, business_name)
            print("Buyer profile created.")
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    def _buyer_browse_marketplace(self):
        listings = self.marketplace_service.get_available_listings()
        if not listings:
            print("No active listings available.")
        for l in listings:
            farmer = self.user_repo.get(l.farmer_id)
            print(f"ID: {l.id} | {l.product_name} ({l.category}) | {l.quantity_available} {l.unit} | {l.price_per_unit} SLE | Farmer: {farmer.full_name if farmer else 'Unknown'} | {l.collection_location}")
        press_enter()

    def _buyer_place_order(self):
        header("PLACE ORDER")
        listings = self.marketplace_service.get_available_listings()
        if not listings:
            print("No active listings available.")
            press_enter()
            return
        items = []
        while True:
            for l in listings:
                print(f"{l.id}: {l.product_name} - {l.quantity_available} {l.unit} @ {l.price_per_unit} SLE")
            listing_id = prompt_non_empty("Enter Listing ID to add (or 'done' to finish): ")
            if listing_id.lower() == "done":
                break
            listing = self.listing_repo.get(listing_id)
            if listing is None:
                print("Error: listing not found.")
                continue
            qty = prompt_float(f"Quantity ({listing.unit}): ")
            items.append({"listing_id": listing_id, "quantity": qty})
            more = prompt("Add another item? (y/n): ").lower()
            if more != "y":
                break
        if not items:
            print("No items added.")
            press_enter()
            return
        try:
            order = self.order_service.create_order(self.current_user.id, items)
            print(f"Order created! Reference: {order.order_reference} | Total: {order.total_value} SLE")
            self.notification_service.notify(
                self.current_user.id, f"Order {order.order_reference} placed.", "order"
            )
            # notify farmers
            for item in order.items:
                self.notification_service.notify(
                    item.farmer_id, f"New order received: {order.order_reference}", "order"
                )
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    def _buyer_view_orders(self):
        orders = self.order_service.get_orders_by_buyer(self.current_user.id)
        if not orders:
            print("No orders found.")
        for o in orders:
            print(f"Order {o.order_reference} | Status: {o.status} | Total: {o.total_value} SLE | Items: {len(o.items)}")
        press_enter()

    def _buyer_simulate_payment(self):
        order_id = prompt_non_empty("Order ID to pay: ")
        order = self.order_service.get_order(order_id)
        if order is None:
            print("Error: order not found.")
            press_enter()
            return
        if order.buyer_id != self.current_user.id:
            print("Error: not authorised for this order.")
            press_enter()
            return
        print(f"Order total: {order.total_value} SLE")
        method = prompt_non_empty("Payment method (e.g. Mobile Money): ")
        try:
            payment = self.payment_service.initiate_payment(order_id, order.total_value, method)
            print(f"Payment initiated (Reference: {payment.payment_reference}, status: {payment.status}).")
            simulate = confirm("Simulate payment provider confirmation?")
            if simulate:
                success = confirm("Simulate successful payment? (n = failed)")
                self.payment_service.simulate_payment_provider(payment.id, success)
                if success:
                    print("Payment successful. Funds held in escrow (simulated).")
                    self.payment_service.hold_payment_escrow(payment.id)
                    self.notification_service.notify(
                        self.current_user.id, f"Payment {payment.payment_reference} confirmed and held in escrow.", "payment"
                    )
                else:
                    print("Payment failed.")
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    def _buyer_view_order_history(self):
        orders = self.buyer_service.get_order_history(self.current_user.id)
        for o in orders:
            print(f"Order {o.order_reference} | Status: {o.status} | Total: {o.total_value} SLE")
        press_enter()

    # ---------------- Transporter menu ----------------
    def _transporter_menu(self):
        while self.current_user and self.current_user.is_transporter():
            user = self.current_user
            header(f"TRANSPORTER MENU - {user.full_name}")
            print("1. View Profile")
            print("2. Create/Update Transporter Profile")
            print("3. Update Availability")
            print("4. View Available Deliveries")
            print("5. View My Deliveries")
            print("6. Update Delivery Status")
            print("0. Logout")
            choice = prompt("Select an option: ")
            if choice == "1":
                self._transporter_view_profile()
            elif choice == "2":
                self._transporter_create_profile()
            elif choice == "3":
                self._transporter_update_availability()
            elif choice == "4":
                self._transporter_view_available_deliveries()
            elif choice == "5":
                self._transporter_view_my_deliveries()
            elif choice == "6":
                self._transporter_update_delivery_status()
            elif choice == "0":
                self._logout()
            else:
                print("Error: invalid option.")
                press_enter()

    def _transporter_view_profile(self):
        profile = self.transporter_service.get_profile(self.current_user.id)
        if profile is None:
            print("No transporter profile found.")
        else:
            print(f"Vehicle: {profile.vehicle_type} | Capacity: {profile.vehicle_capacity_kg} kg")
            print(f"Locations: {profile.operating_locations} | Availability: {profile.availability_status}")
        press_enter()

    def _transporter_create_profile(self):
        vehicle_type = prompt_non_empty("Vehicle type: ")
        capacity = prompt_float("Vehicle capacity (kg): ")
        locations = prompt_non_empty("Operating locations: ")
        try:
            self.transporter_service.create_profile(
                self.current_user.id, vehicle_type, capacity, locations
            )
            print("Transporter profile created.")
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    def _transporter_update_availability(self):
        print("1. Available  2. Unavailable  3. Busy")
        c = prompt("Select (1-3): ")
        status_map = {"1": "available", "2": "unavailable", "3": "busy"}
        status = status_map.get(c)
        if status is None:
            print("Error: invalid choice.")
            press_enter()
            return
        try:
            self.transporter_service.update_availability(self.current_user.id, status)
            print(f"Availability set to {status}.")
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    def _transporter_view_available_deliveries(self):
        deliveries = self.delivery_service.get_pending_assignment()
        if not deliveries:
            print("No deliveries pending assignment.")
        for d in deliveries:
            print(f"ID: {d.id} | Ref: {d.delivery_reference} | Order: {d.order_id} | {d.pickup_location} -> {d.destination} | Est: {d.estimated_cost} SLE")
        press_enter()

    def _transporter_view_my_deliveries(self):
        deliveries = self.delivery_service.get_deliveries_by_transporter(self.current_user.id)
        if not deliveries:
            print("No deliveries assigned.")
        for d in deliveries:
            print(f"ID: {d.id} | Ref: {d.delivery_reference} | Status: {d.status} | {d.pickup_location} -> {d.destination}")
        press_enter()

    def _transporter_update_delivery_status(self):
        delivery_id = prompt_non_empty("Delivery ID: ")
        delivery = self.delivery_service.get_delivery(delivery_id)
        if delivery is None or delivery.transporter_id != self.current_user.id:
            print("Error: delivery not found or not assigned to you.")
            press_enter()
            return
        print(f"Current status: {delivery.status}")
        print("Transitions: 1. Pickup Scheduled  2. Collected  3. In Transit  4. Delivered  5. Failed  6. Cancelled")
        c = prompt("Select (1-6): ")
        trans_map = {
            "1": "Pickup Scheduled", "2": "Collected", "3": "In Transit",
            "4": "Delivered", "5": "Failed", "6": "Cancelled",
        }
        new_status = trans_map.get(c)
        if new_status is None:
            print("Error: invalid choice.")
            press_enter()
            return
        try:
            self.delivery_service.assign_transporter(delivery_id, self.current_user.id) if delivery.status == "Pending Assignment" else None
            if new_status == "Pickup Scheduled":
                self.delivery_service.schedule_pickup(delivery_id)
            elif new_status == "Collected":
                self.delivery_service.mark_collected(delivery_id)
            elif new_status == "In Transit":
                self.delivery_service.mark_in_transit(delivery_id)
            elif new_status == "Delivered":
                self.delivery_service.mark_delivered(delivery_id)
            elif new_status == "Failed":
                self.delivery_service.mark_failed(delivery_id)
            elif new_status == "Cancelled":
                self.delivery_service.cancel_delivery(delivery_id)
            print(f"Delivery status updated to {new_status}.")
        except (ValidationError, ValueError) as e:
            print(f"Error: {e}")
        press_enter()

    # ---------------- Admin menu ----------------
    def _admin_menu(self):
        while self.current_user and self.current_user.is_admin():
            header("ADMINISTRATION & REPORTS")
            print("1. View All Users")
            print("2. View All Farmers")
            print("3. View All Buyers")
            print("4. View All Transporters")
            print("5. View All Listings")
            print("6. View All Orders")
            print("7. View Payments")
            print("8. View Deliveries")
            print("9. Generate Report")
            print("10. View Activity Logs")
            print("0. Logout")
            choice = prompt("Select an option: ")
            if choice == "1":
                self._admin_view_users()
            elif choice == "2":
                self._admin_view_farmers()
            elif choice == "3":
                self._admin_view_buyers()
            elif choice == "4":
                self._admin_view_transporters()
            elif choice == "5":
                self._admin_view_listings()
            elif choice == "6":
                self._admin_view_orders()
            elif choice == "7":
                self._admin_view_payments()
            elif choice == "8":
                self._admin_view_deliveries()
            elif choice == "9":
                self._admin_generate_report()
            elif choice == "10":
                self._admin_view_activity_logs()
            elif choice == "0":
                self._logout()
            else:
                print("Error: invalid option.")
                press_enter()

    def _admin_view_users(self):
        for u in self.user_repo.get_all():
            print(f"{u.id} | {u.username} | {u.role} | {'Active' if u.is_active else 'Inactive'}")
        press_enter()

    def _admin_view_farmers(self):
        for u in self.user_repo.get_by_role("farmer"):
            print(f"{u.id} | {u.full_name} | {u.district} | {'Active' if u.is_active else 'Inactive'}")
        press_enter()

    def _admin_view_buyers(self):
        for u in self.user_repo.get_by_role("buyer"):
            print(f"{u.id} | {u.full_name} | {'Active' if u.is_active else 'Inactive'}")
        press_enter()

    def _admin_view_transporters(self):
        for u in self.user_repo.get_by_role("transporter"):
            p = getattr(u, "profile", None)
            print(f"{u.id} | {u.full_name} | {p.availability_status if p else 'N/A'}")
        press_enter()

    def _admin_view_listings(self):
        for l in self.listing_repo.get_all():
            print(f"{l.id} | {l.product_name} | {l.quantity_available} {l.unit} | {l.price_per_unit} SLE | {'Active' if l.is_active else 'Inactive'}")
        press_enter()

    def _admin_view_orders(self):
        for o in self.order_repo.get_all():
            print(f"{o.order_reference} | Buyer: {o.buyer_id} | Status: {o.status} | Total: {o.total_value} SLE")
        press_enter()

    def _admin_view_payments(self):
        for p in self.payment_repo.get_all():
            print(f"{p.payment_reference} | Order: {p.order_id} | {p.amount} SLE | {p.status} | Held: {p.held} | Released: {p.released}")
        press_enter()

    def _admin_view_deliveries(self):
        for d in self.delivery_repo.get_all():
            print(f"{d.delivery_reference} | Order: {d.order_id} | Transporter: {d.transporter_id or 'Unassigned'} | {d.status}")
        press_enter()

    def _admin_generate_report(self):
        report = self.reporting_service.generate_report()
        header("OPERATIONAL REPORT")
        for k, v in report.items():
            if k == "delivery_performance":
                print("Delivery Performance:")
                for k2, v2 in v.items():
                    print(f"  {k2}: {v2}")
            else:
                print(f"{k}: {v}")
        press_enter()

    def _admin_view_activity_logs(self):
        for log in self.notification_service.get_activity_logs():
            print(f"{log.created_at} | {log.user_id} | {log.action} | {log.entity_type}:{log.entity_id}")
        press_enter()
