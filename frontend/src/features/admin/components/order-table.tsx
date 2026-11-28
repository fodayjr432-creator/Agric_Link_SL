import Link from "next/link";
import { Button } from "@/components/ui/button";
import { DataTable } from "@/components/shared/data-table";
import { StatusBadge } from "@/components/shared/status-badge";
import { formatDateTime, formatSle } from "@/lib/admin/format";
import type { AdminOrder } from "@/lib/admin/types";

export function OrderTable({ orders }: { orders: AdminOrder[] }) {
  return <DataTable
    rows={orders}
    rowKey={(order) => order.id}
    emptyTitle="No orders found"
    emptyDescription="Orders will appear here when buyers place them."
    columns={[
      { key: "reference", header: "Order", render: (order) => <span className="font-medium">{order.order_reference}</span> },
      { key: "buyer", header: "Buyer", render: (order) => order.buyer_username },
      { key: "status", header: "Status", render: (order) => <StatusBadge status={order.status} /> },
      { key: "total", header: "Total", render: (order) => formatSle(order.total_value) },
      { key: "created", header: "Created", render: (order) => <span className="text-muted-foreground">{formatDateTime(order.created_at)}</span> },
      { key: "action", header: "", render: (order) => <Button asChild variant="ghost" size="sm"><Link href={`/dashboard/administrator/orders/${order.id}`}>View</Link></Button> },
    ]}
  />;
}