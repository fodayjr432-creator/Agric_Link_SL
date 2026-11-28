import { render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { adminApi } from "@/lib/admin/api";
import { AdministratorOverview } from "./administrator-overview";
import type { ActivityLog, AdminReport } from "@/lib/admin/types";

vi.mock("@/lib/admin/api", () => ({ adminApi: { reports: vi.fn(), activityLogs: vi.fn() } }));

const report: AdminReport = {
  total_registered_farmers: 12,
  total_registered_buyers: 8,
  total_transporters: 3,
  total_active_listings: 20,
  total_orders: 15,
  completed_orders: 4,
  pending_orders: 2,
  total_recorded_sales: "5000.00",
  total_successful_simulated_payments: 4,
  delivery_performance: { total_orders: 15, delivered: 3, completed: 4, completion_rate: 26.7 },
};

const activity: ActivityLog = {
  id: "log-1", user: "admin-1", action: "order_accepted", entity_type: "order",
  entity_id: "order-1", created_at: "2026-11-28T10:00:00Z",
};

describe("AdministratorOverview", () => {
  it("renders real report metrics and recent activity", async () => {
    vi.mocked(adminApi.reports).mockResolvedValue(report);
    vi.mocked(adminApi.activityLogs).mockResolvedValue([activity]);
    render(<AdministratorOverview />);
    expect(await screen.findByText("Registered farmers")).toBeInTheDocument();
    expect(screen.getByText("12")).toBeInTheDocument();
    expect(screen.getByText("SLE 5,000.00")).toBeInTheDocument();
    expect(screen.getByText("order_accepted")).toBeInTheDocument();
    expect(screen.getByText(/Count only. Payments are simulated/)).toBeInTheDocument();
  });

  it("shows an error state when the backend fails", async () => {
    vi.mocked(adminApi.reports).mockRejectedValue(new Error("Reports unavailable"));
    vi.mocked(adminApi.activityLogs).mockResolvedValue([]);
    render(<AdministratorOverview />);
    expect(await screen.findByText("Unable to load overview")).toBeInTheDocument();
    expect(screen.getByText("Reports unavailable")).toBeInTheDocument();
  });
});