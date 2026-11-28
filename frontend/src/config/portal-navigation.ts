import type { BackendRole } from "@/types/auth";
import type { NavigationIcon, NavigationItem } from "@/components/layout/portal-shell";
type PortalKey = BackendRole | "business-buyer";
const pending = (label: string, icon: NavigationIcon): NavigationItem => ({ label, icon, disabled: true });
const overview = (label = "Overview"): NavigationItem => ({ label, href: "/", icon: "dashboard" });
export const portalNavigation: Record<PortalKey, NavigationItem[]> = {
  administrator: [overview(), pending("Users", "users"), pending("Listings", "package"), pending("Orders", "orders"), pending("Payments", "wallet"), pending("Deliveries", "truck"), pending("Reports", "chart"), pending("Activity", "activity"), pending("Notifications", "bell")],
  farmer: [overview(), pending("My listings", "package"), pending("Orders", "orders"), pending("Market prices", "chart"), pending("Notifications", "bell")],
  buyer: [overview(), pending("Marketplace", "basket"), pending("My orders", "orders"), pending("Payments", "wallet"), pending("Deliveries", "truck"), pending("Notifications", "bell")],
  transporter: [overview(), pending("Assigned deliveries", "truck"), pending("Delivery history", "orders"), pending("Profile", "users")],
  "business-buyer": [overview("Business overview"), pending("Marketplace", "basket"), pending("Orders", "orders"), pending("Payments", "wallet"), pending("Deliveries", "truck")],
};
