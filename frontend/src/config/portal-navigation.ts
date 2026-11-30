import type { BackendRole } from "@/types/auth";
import type { NavigationIcon, NavigationItem } from "@/components/layout/portal-shell";
import { adminNavigation } from "@/features/admin/components/admin-navigation";
type PortalKey = BackendRole | "business-buyer";
const pending = (label: string, icon: NavigationIcon): NavigationItem => ({ label, icon, disabled: true });
const overview = (label = "Overview"): NavigationItem => ({ label, href: "/", icon: "dashboard" });
export const portalNavigation: Record<PortalKey, NavigationItem[]> = {
  administrator: adminNavigation,
  farmer: [overview(), { label: "My listings", href: "/dashboard/farmer/listings", icon: "package" }, { label: "Orders", href: "/dashboard/farmer/orders", icon: "orders" }, { label: "Farm profile", href: "/dashboard/farmer/profile", icon: "users" }, { label: "Notifications", href: "/dashboard/farmer/notifications", icon: "bell" }, pending("Market prices", "chart")],
  buyer: [overview(), { label: "Marketplace", href: "/marketplace", icon: "basket" }, { label: "My orders", href: "/dashboard/buyer/orders", icon: "orders" }, { label: "Buyer profile", href: "/dashboard/buyer/profile", icon: "users" }, { label: "Notifications", href: "/dashboard/buyer/notifications", icon: "bell" }],
  transporter: [overview(), { label: "Deliveries", href: "/dashboard/transporter/deliveries", icon: "truck" }, { label: "Delivery history", href: "/dashboard/transporter/history", icon: "orders" }, { label: "Profile", href: "/dashboard/transporter/profile", icon: "users" }, { label: "Notifications", href: "/dashboard/transporter/notifications", icon: "bell" }],
  "business-buyer": [
    { label: "Business overview", href: "/dashboard/business-buyer", icon: "dashboard" },
    { label: "Marketplace", href: "/marketplace", icon: "basket" },
    { label: "Orders", href: "/dashboard/business-buyer/orders", icon: "orders" },
    { label: "Business profile", href: "/dashboard/business-buyer/profile", icon: "users" },
    { label: "Notifications", href: "/dashboard/business-buyer/notifications", icon: "bell" },
  ],
};
