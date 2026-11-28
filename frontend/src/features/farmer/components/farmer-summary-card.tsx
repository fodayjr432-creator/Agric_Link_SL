import type { LucideIcon } from "lucide-react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";

export function FarmerSummaryCard({ label, value, description, icon: Icon }: {
  label: string;
  value: string | number;
  description?: string;
  icon: LucideIcon;
}) {
  return <Card size="sm">
    <CardHeader className="flex-row items-start justify-between gap-3">
      <div className="space-y-1">
        <CardDescription>{label}</CardDescription>
        <CardTitle className="text-2xl font-semibold tracking-tight">{value}</CardTitle>
      </div>
      <span className="flex size-9 shrink-0 items-center justify-center rounded-lg bg-primary-soft text-primary"><Icon aria-hidden="true" className="size-4" /></span>
    </CardHeader>
    {description && <CardContent className="text-xs leading-5 text-muted-foreground">{description}</CardContent>}
  </Card>;
}
