import type { ReactNode } from "react";
import { Label } from "@/components/ui/label";
export function Field({ id, label, description, error, children }: {
  id: string; label: string; description?: string; error?: string;
  children: (props: { id: string; describedBy?: string; invalid: boolean }) => ReactNode;
}) {
  const describedBy = [description ? id + "-description" : undefined, error ? id + "-error" : undefined].filter(Boolean).join(" ") || undefined;
  return <div className="space-y-2"><Label htmlFor={id}>{label}</Label>
    {children({ id, describedBy, invalid: Boolean(error) })}
    {description && <p id={id + "-description"} className="text-sm text-muted-foreground">{description}</p>}
    {error && <p id={id + "-error"} className="text-sm font-medium text-destructive" role="alert">{error}</p>}
  </div>;
}
