import { Badge } from "@/components/ui/badge";

const statusStyles: Record<string, string> = {
  Pending: "border-amber-200 bg-amber-50 text-amber-900",
  "Payment Pending": "border-amber-200 bg-amber-50 text-amber-900",
  "Pending Assignment": "border-amber-200 bg-amber-50 text-amber-900",
  Unavailable: "border-amber-200 bg-amber-50 text-amber-900",
  "Out of stock": "border-amber-200 bg-amber-50 text-amber-900",
  Accepted: "border-sky-200 bg-sky-50 text-sky-900",
  Processing: "border-sky-200 bg-sky-50 text-sky-900",
  Assigned: "border-sky-200 bg-sky-50 text-sky-900",
  "Pickup Scheduled": "border-indigo-200 bg-indigo-50 text-indigo-900",
  "Ready for Collection": "border-indigo-200 bg-indigo-50 text-indigo-900",
  Collected: "border-violet-200 bg-violet-50 text-violet-900",
  Held: "border-violet-200 bg-violet-50 text-violet-900",
  "In Transit": "border-primary/20 bg-primary-soft text-primary",
  Paid: "border-emerald-200 bg-emerald-50 text-emerald-900",
  Successful: "border-emerald-200 bg-emerald-50 text-emerald-900",
  Released: "border-emerald-200 bg-emerald-50 text-emerald-900",
  Delivered: "border-emerald-200 bg-emerald-50 text-emerald-900",
  Completed: "border-emerald-200 bg-emerald-50 text-emerald-900",
  Active: "border-emerald-200 bg-emerald-50 text-emerald-900",
  Available: "border-emerald-200 bg-emerald-50 text-emerald-900",
  Rejected: "border-slate-200 bg-slate-100 text-slate-700",
  Cancelled: "border-slate-200 bg-slate-100 text-slate-700",
  Inactive: "border-slate-200 bg-slate-100 text-slate-700",
  Deactivated: "border-slate-200 bg-slate-100 text-slate-700",
  Refunded: "border-slate-200 bg-slate-100 text-slate-700",
  Failed: "border-rose-200 bg-rose-50 text-rose-900",
  Disputed: "border-rose-200 bg-rose-50 text-rose-900",
};

export function StatusBadge({ status }: { status: string }) {
  return <Badge variant="outline" className={statusStyles[status] ?? "border-border bg-muted text-foreground"}>{status}</Badge>;
}