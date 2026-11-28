import { redirect } from "next/navigation";
import { AuthShell } from "@/features/auth/components/auth-shell";
import { OnboardingBuyerForm } from "@/features/auth/components/onboarding-buyer-form";
import { ErrorState } from "@/components/shared/error-state";
import { getAuthContext } from "@/lib/auth/profile-server";
import { dashboardPath, isProfileComplete, loginPath } from "@/lib/auth/routing";

export default async function BuyerOnboardingPage({ searchParams }: {
  searchParams: Promise<{ welcome?: string | string[] }>;
}) {
  const params = await searchParams;
  const welcome = Array.isArray(params.welcome) ? params.welcome[0] : params.welcome;
  const context = await getAuthContext();
  if (context.status === "anonymous") redirect(loginPath());
  if (context.status === "expired") redirect(loginPath("expired"));
  if (context.status === "unavailable") {
    return <AuthShell title="Buyer onboarding unavailable" description="We could not verify your session.">
      <ErrorState title="Session unavailable" description="Please try again later. If the problem continues, sign in again." />
    </AuthShell>;
  }
  if (context.user.role !== "buyer") redirect(dashboardPath(context.user.role));
  if (isProfileComplete("buyer", context.profile) && welcome !== "1") redirect(dashboardPath("buyer"));
  const initialProfile = context.profile && "buyer_type" in context.profile ? context.profile : null;

  return <AuthShell
    title="Complete your buyer profile"
    description="Tell the marketplace whether you buy as an individual or a business."
    footer={<p className="text-center text-xs leading-5">Your authenticated session is preserved while this profile is saved.</p>}
  >
    <OnboardingBuyerForm initialProfile={initialProfile} />
  </AuthShell>;
}