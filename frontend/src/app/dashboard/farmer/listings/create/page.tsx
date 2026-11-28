"use client";
import { useEffect, useState } from "react";
import { Loader2 } from "lucide-react";
import { PageHeading } from "@/components/shared/page-heading";
import { ProductForm } from "@/features/farmer/components/product-form";
import { useRouter } from "next/navigation";

export default function FarmerCreateListingPage() {
  const router = useRouter();
  const [loading, setLoading] = useState(true);
  useEffect(() => {
    const timer = window.setTimeout(() => { setLoading(false); }, 0);
    return () => window.clearTimeout(timer);
  }, []);

  if (loading) return <div className="space-y-4"><Loader2 aria-hidden="true" className="size-6 animate-spin" /><p className="text-sm text-muted-foreground">Preparing the listing form…</p></div>;
  return <>
    <PageHeading title="List a new product" description="Provide your produce details. Prices are in Sierra Leonean leones (SLE)." />
    <ProductForm mode="create" onSuccess={() => {
      router.replace("/dashboard/farmer/listings");
      router.refresh();
    }} />
    <p className="mt-4 rounded-xl border border-dashed border-[#cbd8ca] bg-[#f8faf7] p-4 text-sm text-center text-secondary">Images are not yet supported. Buyers see your product name, category, quantity, unit, price and collection location.</p>
  </>;
}
