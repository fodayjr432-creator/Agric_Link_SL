"use client";
import { useCallback, useEffect, useMemo, useState } from "react";
import { Loader2, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { ActivityList } from "@/features/admin/components/activity-list";
import { adminApi } from "@/lib/admin/api";
import type { ActivityLog } from "@/lib/admin/types";

export default function AdministratorActivityPage() {
  const [logs, setLogs] = useState<ActivityLog[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [search, setSearch] = useState("");

  const load = useCallback(async () => {
    try {
      setLogs(await adminApi.activityLogs());
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load activity logs.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  const filtered = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) return logs;
    return logs.filter((log) => [log.user ?? "", log.action, log.entity_type, log.entity_id]
      .some((value) => value.toLowerCase().includes(query)));
  }, [logs, search]);

  return <>
    <PageHeading
      title="Activity logs"
      description="Read-only platform activity recorded by Django. Authentication session history is not complete."
      action={<Button variant="outline" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading}>
        {loading ? <Loader2 aria-hidden="true" className="size-4 animate-spin" /> : <RefreshCw aria-hidden="true" className="size-4" />}Refresh
      </Button>}
    />
    <Input aria-label="Filter activity" placeholder="Filter by actor, action or entity" value={search} onChange={(event) => setSearch(event.target.value)} className="mb-4 sm:max-w-md" />
    {loading ? <Skeleton className="h-64 rounded-xl" /> : error ? <ErrorState title="Unable to load activity" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} /> : <ActivityList logs={filtered} />}
  </>;
}