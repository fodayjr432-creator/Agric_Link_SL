"use client";
import { useCallback, useEffect, useState } from "react";
import { Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { buyerApi } from "@/lib/buyer/api";
import { formatDateTime } from "@/lib/farmer/format";
import type { BuyerNotification } from "@/lib/buyer/types";

interface BusinessBuyerNotificationListProps {
  onRefresh?: () => void;
}

export function BusinessBuyerNotificationList({ onRefresh }: BusinessBuyerNotificationListProps) {
  const [notifications, setNotifications] = useState<BuyerNotification[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setNotifications(await buyerApi.notifications());
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load notifications.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  async function markRead(id: string) {
    setActionError(null);
    try {
      await buyerApi.markNotificationRead(id);
      setNotifications((current) => current.map((item) => item.id === id ? { ...item, is_read: true } : item));
    } catch (readError) {
      setActionError(readError instanceof Error ? readError.message : "Unable to mark this notification as read.");
    }
  }

  const unreadCount = notifications.filter((item) => !item.is_read).length;

  if (loading) return (
    <div className="space-y-3">
      {[0, 1, 2].map((index) => <Skeleton className="h-12 w-full" key={index} />)}
    </div>
  );
  if (error) return <ErrorState title="Unable to load notifications" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} />;

  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between gap-3">
        <div className="space-y-1">
          <CardTitle>Notifications</CardTitle>
          <CardDescription>{unreadCount ? `${unreadCount} unread` : "No unread notifications"}</CardDescription>
        </div>
        {onRefresh && <Button variant="outline" size="sm" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading}>
          {loading ? <span className="flex items-center gap-1"><Loader2 className="size-3 animate-spin" />Refresh</span> : <span>Refresh</span>}
        </Button>}
      </CardHeader>
      <CardContent>
        {actionError && <p role="alert" className="mb-3 rounded-lg border border-destructive/20 bg-destructive/5 p-3 text-sm text-destructive">{actionError}</p>}
        {notifications.length ? (
          <div className="divide-y divide-border">
            {notifications.map((item) => (
              <button type="button" key={item.id} disabled={item.is_read} className="group flex w-full items-start gap-3 p-4 text-left transition-colors hover:bg-muted/50 disabled:cursor-default" onClick={() => void markRead(item.id)} aria-label={item.is_read ? "Read notification" : `Mark notification as read: ${item.message}`}>
                <div className="min-w-0">
                  <p className={!item.is_read ? "font-medium text-foreground" : "text-sm text-muted-foreground"}>{item.message}</p>
                  <p className="mt-1 text-xs text-muted-foreground">{item.notification_type} &middot; {formatDateTime(item.created_at)}</p>
                </div>
                {!item.is_read && <span className="flex size-1.5 shrink-0 rounded-full bg-primary" aria-hidden="true" />}
              </button>
            ))}
          </div>
        ) : (
          <EmptyState title="No notifications" description="Notifications from the AgriLink platform will appear here." />
        )}
      </CardContent>
    </Card>
  );
}