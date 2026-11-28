import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ActivityList } from "./activity-list";
import type { ActivityLog } from "@/lib/admin/types";

const log: ActivityLog = {
  id: "log-1", user: "admin-1", action: "account_deactivated", entity_type: "user",
  entity_id: "farmer-1", created_at: "2026-11-28T10:00:00Z",
};

describe("ActivityList", () => {
  it("renders real activity fields", () => {
    render(<ActivityList logs={[log]} />);
    expect(screen.getByText("account_deactivated")).toBeInTheDocument();
    expect(screen.getByText("admin-1")).toBeInTheDocument();
    expect(screen.getByText("user")).toBeInTheDocument();
    expect(screen.getByText("farmer-1")).toBeInTheDocument();
  });

  it("shows an empty state when no activity exists", () => {
    render(<ActivityList logs={[]} />);
    expect(screen.getByText("No activity recorded yet")).toBeInTheDocument();
  });
});