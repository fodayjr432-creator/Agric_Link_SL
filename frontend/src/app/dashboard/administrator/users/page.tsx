import { redirect } from "next/navigation";
import { AdministratorUsersView } from "@/features/admin/components/administrator-users-view";
import { getAuthContext } from "@/lib/auth/profile-server";
import { dashboardPath, loginPath } from "@/lib/auth/routing";

export default async function AdministratorUsersPage() {
  const context = await getAuthContext();
  if (context.status === "anonymous") redirect(loginPath());
  if (context.status === "expired") redirect(loginPath("expired"));
  if (context.status === "unavailable" || context.user.role !== "administrator") redirect(dashboardPath(context.status === "authenticated" ? context.user.role : "administrator"));
  return <AdministratorUsersView currentUserId={context.user.id} />;
}