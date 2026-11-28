"use client";
import { useCallback, useEffect, useState } from "react";
import { Loader2, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { DataTable } from "@/components/shared/data-table";
import { ErrorState } from "@/components/shared/error-state";
import { PageHeading } from "@/components/shared/page-heading";
import { MarketPriceForm } from "@/features/admin/components/market-price-form";
import { adminApi } from "@/lib/admin/api";
import { formatDateTime, formatSle } from "@/lib/admin/format";
import type { MarketPrice } from "@/lib/admin/types";

export default function AdministratorMarketPricesPage() {
  const [prices, setPrices] = useState<MarketPrice[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      setPrices(await adminApi.marketPrices());
      setError(null);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load market prices.");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const timer = window.setTimeout(() => { void load(); }, 0);
    return () => window.clearTimeout(timer);
  }, [load]);

  return <>
    <PageHeading
      title="Market prices"
      description="Recorded market-price observations. Editing and deletion are not supported by the backend."
      action={<Button variant="outline" onClick={() => { setLoading(true); setError(null); void load(); }} disabled={loading}>
        {loading ? <Loader2 aria-hidden="true" className="size-4 animate-spin" /> : <RefreshCw aria-hidden="true" className="size-4" />}Refresh
      </Button>}
    />
    <Card className="mb-6">
      <CardHeader><CardTitle>Record a market price</CardTitle></CardHeader>
      <CardContent><MarketPriceForm onCreated={() => { setLoading(true); setError(null); void load(); }} /></CardContent>
    </Card>
    {loading ? <Skeleton className="h-64 rounded-xl" /> : error ? <ErrorState title="Unable to load market prices" description={error} onRetry={() => { setLoading(true); setError(null); void load(); }} /> : <DataTable
      rows={prices}
      rowKey={(price) => price.id}
      emptyTitle="No market prices recorded"
      emptyDescription="Recorded observations will appear here."
      columns={[
        { key: "product", header: "Product", render: (price) => <span className="font-medium">{price.product_name}</span> },
        { key: "location", header: "Location", render: (price) => price.location },
        { key: "price", header: "Price per unit", render: (price) => formatSle(price.price_per_unit) },
        { key: "observed", header: "Observed", render: (price) => <span className="text-muted-foreground">{formatDateTime(price.observation_date)}</span> },
        { key: "created", header: "Recorded", render: (price) => <span className="text-muted-foreground">{formatDateTime(price.created_at)}</span> },
      ]}
    />}
  </>;
}