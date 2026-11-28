import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { EmptyState } from "./empty-state";

describe("EmptyState", () => {
  it("shows a clear heading and next-step explanation", () => {
    render(<EmptyState title="No listings yet" description="Available produce will appear here." />);
    expect(screen.getByRole("heading", { name: "No listings yet" })).toBeInTheDocument();
    expect(screen.getByText("Available produce will appear here.")).toBeInTheDocument();
  });
});
