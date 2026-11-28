import { redirect } from "next/navigation";
import { AuthShell } from "@/features/auth/components/auth-shell";
import { LoginForm } from "@/features/auth/components/login-form";
import { SessionCleanup } from "@/features/auth/components/session-cleanup";
import { getAuthContext } from "@/lib/auth/profile-server";
import { destinationForUser } from "@/lib/auth/routing";

export default async function LoginPage({ searchParams }: {
  searchParams: Promise<{ reason?: string | string[] }>;
}) {
  const params = await searchParams;
  const reason = Array.isArray(params.reason) ? params.reason[0] : params.reason;
  const context = await getAuthContext();
  if (context.status === "authenticated") redirect(destinationForUser(context.user, context.profile));

  return <>
    <SessionCleanup active={reason === "expired"} />
    <AuthShell
      title="Sign in to AgriLink SL"
      description="Access your farmer, buyer or administrator workspace."
      footer={<p className="text-center text-xs leading-5">Access tokens are kept in a secure HttpOnly cookie. This browser cannot read or copy them.</p>}
    >
      <LoginForm expired={reason === "expired"} loggedOut={reason === "loggedOut"} />
    </AuthShell>
  </>;
}