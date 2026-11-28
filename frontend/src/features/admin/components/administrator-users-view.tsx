"use client";
import { useCallback, useEffect, useMemo, useState } from "react";
import { Loader2, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Skeleton } from "@/components/ui/skeleton";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { UserTable } from "./user-table";
import { adminApi } from "@/lib/admin/api";
import { roleLabels } from "@/lib/auth/routing";
import type { AdminUser } from "@/lib/admin/types";
import type { BackendRole } from "@/types/auth";

export function AdministratorUsersView({ currentUserId }: { currentUserId: string }) {
  const [users, setUsers] = useState<AdminUser[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [role, setRole] = useState("all");
  const [search, setSearch] = useState("");

  const load = useCallback(async () => {
    try {
      setUsers(await adminApi.users(role === "all" ? undefined : role));
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load users.");
    } finally {
      setLoading(false);
    }
  }, [role]);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  const activeAdminCount = useMemo(() => users.filter((user) => user.role === "administrator" && user.is_active).length, [users]);
  const filtered = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) return users;
    return users.filter((user) => [user.username, user.full_name, user.email, user.phone, user.district]
      .some((value) => value.toLowerCase().includes(query)));
  }, [users, search]);

  function handleDeactivated(userId: string) {
    setUsers((current) => current.map((user) => user.id === userId ? { ...user, is_active: false } : user));
  }

  return <>
    <PageHeading
      title="User management"
      description="Read-only user directory with role filtering and audited deactivation. Reactivation and role changes are not available."
      action={<Button variant="outline" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading}>
        {loading ? <Loader2 aria-hidden="true" className="size-4 animate-spin" /> : <RefreshCw aria-hidden="true" className="size-4" />}Refresh
      </Button>}
    />
    <div className="mb-4 flex flex-col gap-3 sm:flex-row">
      <Input aria-label="Search users" placeholder="Search username, name, email, phone or district" value={search} onChange={(event) => setSearch(event.target.value)} className="sm:max-w-md" />
      <select aria-label="Filter by role" value={role} onChange={(event) => { setRole(event.target.value); setLoading(true); setError(null); }} className="h-8 rounded-lg border border-input bg-transparent px-2.5 py-1 text-sm outline-none focus-visible:border-ring focus-visible:ring-3 focus-visible:ring-ring/50">
        <option value="all">All roles</option>
        {(["administrator", "farmer", "buyer", "transporter"] as BackendRole[]).map((item) => <option key={item} value={item}>{roleLabels[item]}</option>)}
      </select>
    </div>
    {loading ? <Skeleton className="h-64 rounded-xl" /> : error ? <ErrorState title="Unable to load users" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} /> : <UserTable
      users={filtered}
      currentUserId={currentUserId}
      activeAdminCount={activeAdminCount}
      onDeactivated={handleDeactivated}
    />}
    <p className="mt-4 rounded-xl border border-amber-200 bg-amber-50 p-3 text-sm leading-6 text-amber-900">The backend does not prevent deactivation of the last active administrator. This screen blocks self-deactivation and administrator deactivation when only one active administrator remains, but Django must enforce the final safeguard.</p>
  </>;
}