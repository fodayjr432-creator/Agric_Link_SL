import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { StatusBadge } from "./status-badge";

const orderStatuses = [
  "Pending", "Accepted", "Rejected", "Payment Pending", "Paid", "Processing",
  "Ready for Collection", "In Transit", "Delivered", "Completed", "Cancelled", "Disputed",
];
const paymentStatuses = ["Pending", "Successful", "Held", "Released", "Failed", "Refunded", "Disputed"];
const deliveryStatuses = [
  "Pending Assignment", "Assigned", "Pickup Scheduled", "Collected",
  "In Transit", "Delivered", "Failed", "Cancelled",
];

describe("StatusBadge", () => {
  it("renders the exact backend status text for every order status", () => {
    for (const status of orderStatuses) {
      const { unmount } = render(<StatusBadge status={status} />);
      expect(screen.getByText(status)).toBeInTheDocument();
      unmount();
    }
  });

  it("renders every payment status with a non-fallback style", () => {
    for (const status of paymentStatuses) {
      const { unmount } = render(<StatusBadge status={status} />);
      const badge = screen.getByText(status);
      expect(badge.className).not.toContain("border-border bg-muted text-foreground");
      unmount();
    }
  });

  it("renders every delivery status with a non-fallback style", () => {
    for (const status of deliveryStatuses) {
      const { unmount } = render(<StatusBadge status={status} />);
      const badge = screen.getByText(status);
      expect(badge.className).not.toContain("border-border bg-muted text-foreground");
      unmount();
    }
  });

  it("uses a neutral fallback for unknown statuses", () => {
    render(<StatusBadge status="Something New" />);
    expect(screen.getByText("Something New").className).toContain("border-border bg-muted text-foreground");
  });

  it("does not rewrite the Paid status into a different label", () => {
    render(<StatusBadge status="Paid" />);
    expect(screen.getByText("Paid")).toBeInTheDocument();
    expect(screen.queryByText(/Payment state recorded/i)).not.toBeInTheDocument();
  });
});