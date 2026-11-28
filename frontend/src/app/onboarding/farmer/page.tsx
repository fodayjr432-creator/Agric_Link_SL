import { redirect } from "next/navigation";
import { AuthShell } from "@/features/auth/components/auth-shell";
import { OnboardingFarmerForm } from "@/features/auth/components/onboarding-farmer-form";
import { ErrorState } from "@/components/shared/error-state";
import { getAuthContext } from "@/lib/auth/profile-server";
import { dashboardPath, isProfileComplete, loginPath } from "@/lib/auth/routing";

export default async function FarmerOnboardingPage() {
  const context = await getAuthContext();
  if (context.status === "anonymous") redirect(loginPath());
  if (context.status === "expired") redirect(loginPath("expired"));
  if (context.status === "unavailable") {
    return <AuthShell title="Farmer onboarding unavailable" description="We could not verify your session.">
      <ErrorState title="Session unavailable" description="Please try again later. If the problem continues, sign in again." />
    </AuthShell>;
  }
  if (context.user.role !== "farmer") redirect(dashboardPath(context.user.role));
  if (isProfileComplete("farmer", context.profile)) redirect(dashboardPath("farmer"));
  const initialProfile = context.profile && "farm_location" in context.profile ? context.profile : null;

  return <AuthShell
    title="Complete your farmer profile"
    description="Add the farm details buyers and transporters need. Your account is already created."
    footer={<p className="text-center text-xs leading-5">Your authenticated session is preserved while this profile is saved.</p>}
  >
    <OnboardingFarmerForm initialProfile={initialProfile} />
  </AuthShell>;
}