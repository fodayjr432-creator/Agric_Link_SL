"use client";
import { Badge } from "@/components/ui/badge";
import { DataTable } from "@/components/shared/data-table";
import { StatusBadge } from "@/components/shared/status-badge";
import { DeactivateUserButton } from "./deactivate-user-button";
import { canDeactivateUser } from "@/lib/admin/access";
import { formatDateTime } from "@/lib/admin/format";
import { roleLabels } from "@/lib/auth/routing";
import type { AdminUser } from "@/lib/admin/types";

export function UserTable({ users, currentUserId, activeAdminCount, onDeactivated }: {
  users: AdminUser[];
  currentUserId: string;
  activeAdminCount: number;
  onDeactivated: (userId: string) => void;
}) {
  return <DataTable
    rows={users}
    rowKey={(user) => user.id}
    emptyTitle="No users found"
    emptyDescription="Registered users will appear here when the backend returns them."
    columns={[
      { key: "username", header: "Username", render: (user) => <span className="font-medium">{user.username}{user.id === currentUserId && <Badge variant="secondary" className="ml-2">You</Badge>}</span> },
      { key: "name", header: "Full name", render: (user) => user.full_name || <span className="text-muted-foreground">Not provided</span> },
      { key: "email", header: "Email", render: (user) => user.email },
      { key: "role", header: "Role", render: (user) => roleLabels[user.role] },
      { key: "phone", header: "Phone", render: (user) => user.phone || <span className="text-muted-foreground">Not provided</span> },
      { key: "district", header: "District", render: (user) => user.district || <span className="text-muted-foreground">Not provided</span> },
      { key: "status", header: "Status", render: (user) => <StatusBadge status={user.is_active ? "Active" : "Deactivated"} /> },
      { key: "created", header: "Created", render: (user) => <span className="text-muted-foreground">{formatDateTime(user.created_at)}</span> },
      { key: "action", header: "Action", render: (user) => <DeactivateUserButton user={user} canDeactivate={canDeactivateUser(user, currentUserId, activeAdminCount)} onDeactivated={onDeactivated} /> },
    ]}
  />;
}