"use client";
import Link from "next/link";
import { Button } from "@/components/ui/button";
import { DataTable } from "@/components/shared/data-table";
import { StatusBadge } from "@/components/shared/status-badge";
import { formatDateTime, formatSle, formatQuantity } from "@/lib/farmer/format";
import type { FarmerListing } from "@/lib/farmer/types";
import { EmptyState } from "@/components/shared/empty-state";
import { Input } from "@/components/ui/input";
import { useMemo, useState } from "react";

export function ListingTable({ listings, onToggle }: {
  listings: FarmerListing[];
  onToggle: (listing: FarmerListing) => void;
}) {
  const [query, setQuery] = useState("");
  const [status, setStatus] = useState("all");
  const filtered = useMemo(() => listings.filter((listing) => {
    const matchesQuery = `${listing.product_name} ${listing.category} ${listing.collection_location}`.toLowerCase().includes(query.trim().toLowerCase());
    const listingStatus = listing.is_available ? "available" : listing.is_active ? "out" : "inactive";
    return matchesQuery && (status === "all" || status === listingStatus);
  }), [listings, query, status]);
  return <div className="space-y-4">
    <div className="grid gap-3 sm:grid-cols-[minmax(0,1fr)_190px]">
      <Input aria-label="Search listings" placeholder="Search product, category or location" value={query} onChange={(event) => setQuery(event.target.value)} />
      <select aria-label="Filter listings by status" value={status} onChange={(event) => setStatus(event.target.value)} className="h-10 rounded-lg border border-border bg-white px-3 text-sm">
        <option value="all">All statuses</option><option value="available">Available</option><option value="out">Out of stock</option><option value="inactive">Inactive</option>
      </select>
    </div>
    {filtered.length ? <DataTable
    rows={filtered}
    rowKey={(listing) => listing.id}
    emptyTitle="No listings yet"
    emptyDescription="Your produce listings will appear here. Use List a new product to create one."
    columns={[
      { key: "product", header: "Product", render: (listing) => <div className="font-medium">{listing.product_name}</div> },
      { key: "category", header: "Category", render: (listing) => <span className="text-muted-foreground">{listing.category}</span> },
      { key: "quantity", header: "Quantity", render: (listing) => <span className="font-medium">{formatQuantity(listing.quantity_available, listing.unit)}</span> },
      { key: "price", header: "Price / unit", render: (listing) => formatSle(listing.price_per_unit) },
      { key: "location", header: "Collection location", render: (listing) => <span className="text-muted-foreground">{listing.collection_location}</span> },
      { key: "status", header: "Status", render: (listing) => <StatusBadge status={listing.is_available ? "Available" : listing.is_active ? "Out of stock" : "Inactive"} /> },
      { key: "created", header: "Created", render: (listing) => <span className="text-muted-foreground text-sm">{formatDateTime(listing.created_at)}</span> },
      {
        key: "actions",
        header: "",
        render: (listing) => <div className="flex gap-2">
          <Button asChild variant="outline" size="sm" className="hidden md:inline"><Link href={`/dashboard/farmer/listings/${listing.id}`}>Edit</Link></Button>
          <Button variant="outline" size="sm" onClick={() => onToggle(listing)}>
            {listing.is_active ? "Deactivate" : "Reactivate"}
          </Button>
        </div>,
      },
    ]}
  /> : <EmptyState title={listings.length ? "No matching listings" : "No listings yet"} description={listings.length ? "Try another search term or status filter." : "Your produce listings will appear here. Use List a new product to create one."} />}
  </div>;
}
