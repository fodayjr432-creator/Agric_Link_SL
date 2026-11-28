import { redirect } from "next/navigation";
import { AuthShell } from "@/features/auth/components/auth-shell";
import { RegisterForm } from "@/features/auth/components/register-form";
import { getAuthContext } from "@/lib/auth/profile-server";
import { destinationForUser } from "@/lib/auth/routing";

export default async function RegisterPage() {
  const context = await getAuthContext();
  if (context.status === "authenticated") redirect(destinationForUser(context.user, context.profile));

  return <AuthShell
    title="Create your AgriLink SL account"
    description="Register as a farmer, buyer or transporter. Administrator accounts are provisioned separately."
    footer={<p className="text-center text-xs leading-5">Registration creates your account and role profile. You will complete the remaining profile details next.</p>}
  >
    <RegisterForm />
  </AuthShell>;
}
