import { Skeleton } from "@/components/ui/skeleton";
export default function Loading() {
  return <div aria-busy="true" aria-label="Loading page" className="space-y-5">
    <Skeleton className="h-9 w-56" /><Skeleton className="h-5 w-96 max-w-full" />
    <div className="grid gap-4 md:grid-cols-3"><Skeleton className="h-40 rounded-xl" /><Skeleton className="h-40 rounded-xl" /><Skeleton className="h-40 rounded-xl" /></div>
  </div>;
}
