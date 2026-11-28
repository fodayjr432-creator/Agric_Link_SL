import type { NavigationItem } from "@/components/layout/portal-shell";

export const adminNavigation: NavigationItem[] = [
  { label: "Overview", href: "/dashboard/administrator", icon: "dashboard" },
  { label: "User Management", href: "/dashboard/administrator/users", icon: "users" },
  { label: "Orders", href: "/dashboard/administrator/orders", icon: "orders" },
  { label: "Market Prices", href: "/dashboard/administrator/market-prices", icon: "chart" },
  { label: "Notifications", href: "/dashboard/administrator/notifications", icon: "bell" },
  { label: "Reports", href: "/dashboard/administrator/reports", icon: "chart" },
  { label: "Activity Logs", href: "/dashboard/administrator/activity", icon: "activity" },
];