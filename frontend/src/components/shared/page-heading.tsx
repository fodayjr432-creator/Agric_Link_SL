import type { ReactNode } from "react";
export function PageHeading({ title, description, action }: { title: string; description?: string; action?: ReactNode }) {
  return <div className="mb-6 flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between"><div>
    <h1 className="text-2xl font-semibold tracking-tight sm:text-3xl">{title}</h1>
    {description && <p className="mt-2 max-w-2xl text-sm leading-6 text-muted-foreground">{description}</p>}
  </div>{action && <div className="shrink-0">{action}</div>}</div>;
}
