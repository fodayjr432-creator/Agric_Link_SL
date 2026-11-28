import { Badge } from "@/components/ui/badge";
import { DataTable } from "@/components/shared/data-table";
import { formatDateTime } from "@/lib/admin/format";
import type { ActivityLog } from "@/lib/admin/types";

export function ActivityList({ logs, emptyTitle = "No activity recorded yet", emptyDescription = "Administrative and platform activity will appear here when recorded." }: {
  logs: ActivityLog[];
  emptyTitle?: string;
  emptyDescription?: string;
}) {
  return <DataTable
    rows={logs}
    rowKey={(log) => log.id}
    emptyTitle={emptyTitle}
    emptyDescription={emptyDescription}
    columns={[
      { key: "created_at", header: "When", render: (log) => <span className="text-muted-foreground">{formatDateTime(log.created_at)}</span> },
      { key: "user", header: "Actor", render: (log) => log.user ?? <span className="text-muted-foreground">System</span> },
      { key: "action", header: "Action", render: (log) => <span className="font-medium">{log.action}</span> },
      { key: "entity", header: "Entity", render: (log) => <span className="flex items-center gap-2"><Badge variant="secondary">{log.entity_type}</Badge><span className="font-mono text-xs text-muted-foreground">{log.entity_id}</span></span> },
    ]}
  />;
}