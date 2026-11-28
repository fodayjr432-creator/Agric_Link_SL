import { render, screen } from "@testing-library/react";
import { Users } from "lucide-react";
import { describe, expect, it } from "vitest";
import { AdminSummaryCard } from "./admin-summary-card";

describe("AdminSummaryCard", () => {
  it("renders real label, value and description", () => {
    render(<AdminSummaryCard label="Registered farmers" value={12} description="From Django reports" icon={Users} />);
    expect(screen.getByText("Registered farmers")).toBeInTheDocument();
    expect(screen.getByText("12")).toBeInTheDocument();
    expect(screen.getByText("From Django reports")).toBeInTheDocument();
  });
});