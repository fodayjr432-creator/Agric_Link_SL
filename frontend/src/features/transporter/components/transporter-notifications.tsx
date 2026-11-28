"use client";

import { useCallback, useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { EmptyState } from "@/components/shared/empty-state";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { Skeleton } from "@/components/ui/skeleton";
import { transporterApi } from "@/lib/transporter/api";
import type { TransporterNotification } from "@/lib/transporter/types";

export function TransporterNotifications() {
  const [items, setItems] = useState<TransporterNotification[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);
  const load = useCallback(async () => { try { setItems(await transporterApi.notifications()); setError(null); } catch (cause) { setError(cause instanceof Error ? cause.message : "Unable to load notifications."); } finally { setLoading(false); } }, []);
  useEffect(() => { const timer = window.setTimeout(() => { void load(); }, 0); return () => window.clearTimeout(timer); }, [load]);
  async function markRead(id: string) { setActionError(null); try { await transporterApi.markNotificationRead(id); setItems((current) => current.map((item) => item.id === id ? { ...item, is_read: true } : item)); } catch (cause) { setActionError(cause instanceof Error ? cause.message : "Unable to mark notification as read."); } }
  if (loading) return <div className="space-y-3"><Skeleton className="h-14"/><Skeleton className="h-40"/></div>;
  if (error) return <ErrorState title="Unable to load notifications" description={error} onRetry={() => { setLoading(true); void load(); }} />;
  return <><PageHeading title="Notifications" description="Delivery and account updates sent to your transporter account."/><Card className="bg-white"><CardHeader className="flex-row items-center justify-between"><CardTitle>{items.filter((item) => !item.is_read).length} unread</CardTitle><Button variant="outline" size="sm" onClick={() => { setLoading(true); void load(); }}>Refresh</Button></CardHeader><CardContent>
    {actionError && <p role="alert" className="mb-3 rounded-lg border border-destructive/20 bg-destructive/5 p-3 text-sm text-destructive">{actionError}</p>}
    {items.length ? <ul className="divide-y divide-border">{items.map((item) => <li key={item.id} className="flex flex-col gap-3 py-4 sm:flex-row sm:items-start sm:justify-between"><div><p className={item.is_read ? "text-sm text-muted-foreground" : "text-sm font-medium"}>{item.message}</p><p className="mt-1 text-xs text-muted-foreground">{item.notification_type} · {new Date(item.created_at).toLocaleString()}</p></div>{!item.is_read && <Button size="sm" variant="outline" onClick={() => void markRead(item.id)}>Mark as read</Button>}</li>)}</ul> : <EmptyState title="No notifications" description="Notifications from AgriLink will appear here."/>}
  </CardContent></Card></>;
}
