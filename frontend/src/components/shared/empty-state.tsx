import { PackageSearch } from "lucide-react";
import type { ReactNode } from "react";
export function EmptyState({ title, description, action }: { title: string; description: string; action?: ReactNode }) {
  return <div className="flex min-h-56 flex-col items-center justify-center rounded-xl border border-dashed bg-white px-6 py-10 text-center">
    <span className="mb-4 flex size-12 items-center justify-center rounded-full bg-secondary text-primary"><PackageSearch aria-hidden="true" className="size-6" /></span>
    <h2 className="text-base font-semibold">{title}</h2><p className="mt-2 max-w-md text-sm leading-6 text-muted-foreground">{description}</p>
    {action && <div className="mt-5">{action}</div>}
  </div>;
}
