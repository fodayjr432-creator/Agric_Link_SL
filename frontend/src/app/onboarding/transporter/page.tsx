import { redirect } from "next/navigation";
import { AuthShell } from "@/features/auth/components/auth-shell";
import { TransporterOnboardingForm } from "@/features/transporter/components/transporter-onboarding-form";
import { ErrorState } from "@/components/shared/error-state";
import { getAuthContext } from "@/lib/auth/profile-server";
import { dashboardPath, isProfileComplete, loginPath } from "@/lib/auth/routing";
import type { TransporterProfile } from "@/types/auth";

export default async function TransporterOnboardingPage() {
  const context = await getAuthContext();
  if (context.status === "anonymous") redirect(loginPath());
  if (context.status === "expired") redirect(loginPath("expired"));
  if (context.status === "unavailable") return <AuthShell title="Transporter setup unavailable" description="We could not verify your session."><ErrorState title="Session unavailable" description="Please try again later. If the problem continues, sign in again."/></AuthShell>;
  if (context.user.role !== "transporter") redirect(dashboardPath(context.user.role));
  if (isProfileComplete("transporter", context.profile)) redirect(dashboardPath("transporter"));
  const profile = context.profile && "vehicle_type" in context.profile ? context.profile as TransporterProfile : null;
  return <AuthShell title="Set up your transporter profile" description="Add your vehicle and operating area to prepare your account for delivery assignments." footer={<p className="text-center text-xs leading-5">Only details supported by the transporter API are requested.</p>}><TransporterOnboardingForm profile={profile}/></AuthShell>;
}
