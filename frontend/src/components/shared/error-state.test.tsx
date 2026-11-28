import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { ErrorState } from "./error-state";
describe("ErrorState", () => {
  it("provides an accessible retry action", async () => {
    const user = userEvent.setup();
    const retry = vi.fn();
    render(<ErrorState description="Try the request again." onRetry={retry} />);
    await user.click(screen.getByRole("button", { name: "Try again" }));
    expect(retry).toHaveBeenCalledOnce();
  });
});
