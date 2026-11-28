import type { ReactNode } from "react";
import { BusinessBuyerLayout } from "@/features/business-buyer/components/business-buyer-layout";

export default function BusinessBuyerPortalLayout({ children }: { children: ReactNode }) {
  return <BusinessBuyerLayout>{children}</BusinessBuyerLayout>;
}
