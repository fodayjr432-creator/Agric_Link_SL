"use client";
import { useCallback, useEffect, useState } from "react";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { NotificationForm } from "@/features/admin/components/notification-form";
import { adminApi } from "@/lib/admin/api";
import type { AdminUser } from "@/lib/admin/types";

export default function AdministratorNotificationsPage() {
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [sent, setSent] = useState(false);

  const load = useCallback(async () => {
    try {
      setUsers(await adminApi.users());
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load users.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  return <>
    <PageHeading title="Notifications" description="Send a platform notification to one registered user. Bulk and role-targeted messaging are not supported." />
    {sent && <Alert className="mb-4"><AlertTitle>Notification sent</AlertTitle><AlertDescription>The notification was created by the backend.</AlertDescription></Alert>}
    {loading ? <Skeleton className="h-64 rounded-xl" /> : error ? <ErrorState title="Unable to load users" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} /> : <Card>
      <CardHeader><CardTitle>Send notification</CardTitle></CardHeader>
      <CardContent>
        {users.length ? <NotificationForm users={users} onSent={() => setSent(true)} /> : <EmptyState title="No users available" description="A registered user is required before a notification can be sent." />}
      </CardContent>
    </Card>}
  </>;
}