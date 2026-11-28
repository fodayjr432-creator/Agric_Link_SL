import { Badge } from "@/components/ui/badge";
const statusStyles: Record<string, string> = {
  Pending: "border-amber-200 bg-amber-50 text-amber-900", Accepted: "border-sky-200 bg-sky-50 text-sky-900",
  Paid: "border-emerald-200 bg-emerald-50 text-emerald-900", Held: "border-violet-200 bg-violet-50 text-violet-900",
  Delivered: "border-emerald-200 bg-emerald-50 text-emerald-900", Completed: "border-emerald-200 bg-emerald-50 text-emerald-900",
  Cancelled: "border-slate-200 bg-slate-100 text-slate-700", Failed: "border-rose-200 bg-rose-50 text-rose-900",
  Active: "border-emerald-200 bg-emerald-50 text-emerald-900", Available: "border-emerald-200 bg-emerald-50 text-emerald-900",
  Inactive: "border-slate-200 bg-slate-100 text-slate-700", Unavailable: "border-amber-200 bg-amber-50 text-amber-900",
};
export function StatusBadge({ status }: { status: string }) {
  return <Badge variant="outline" className={statusStyles[status] ?? "border-border bg-muted text-foreground"}>{status}</Badge>;
}
