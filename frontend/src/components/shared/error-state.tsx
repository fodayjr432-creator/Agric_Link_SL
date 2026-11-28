import { AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
export function ErrorState({ title = "Something went wrong", description, onRetry }: {
  title?: string; description: string; onRetry?: () => void;
}) {
  return <section role="alert" className="flex min-h-56 flex-col items-center justify-center rounded-xl border border-destructive/20 bg-white px-6 py-10 text-center">
    <span className="mb-4 flex size-12 items-center justify-center rounded-full bg-destructive/10 text-destructive"><AlertCircle aria-hidden="true" className="size-6" /></span>
    <h2 className="text-base font-semibold">{title}</h2><p className="mt-2 max-w-md text-sm leading-6 text-muted-foreground">{description}</p>
    {onRetry && <Button className="mt-5" onClick={onRetry} variant="outline">Try again</Button>}
  </section>;
}
