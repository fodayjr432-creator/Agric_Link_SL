import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api/errors";
import { authClient } from "@/lib/auth/client";
import { LoginForm } from "./login-form";

const mocks = vi.hoisted(() => ({ replace: vi.fn(), refresh: vi.fn() }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: mocks.replace, refresh: mocks.refresh }) }));
vi.mock("@/lib/auth/client", () => ({ authClient: { login: vi.fn() } }));

const user = {
  id: "user-1", username: "amina", email: "amina@example.com", role: "farmer" as const,
  phone: "+23277000000", full_name: "Amina Kamara", district: "Eastern", is_active: true,
};

describe("LoginForm", () => {
  it("submits username and password through the BFF and redirects by role", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(authClient.login).mockResolvedValue({ user });
    render(<LoginForm />);
    await userEventInstance.type(screen.getByLabelText("Username"), "amina");
    await userEventInstance.type(screen.getByLabelText("Password"), "pass123");
    await userEventInstance.click(screen.getByRole("button", { name: "Sign in" }));
    await waitFor(() => expect(authClient.login).toHaveBeenCalledWith("amina", "pass123"));
    await waitFor(() => expect(mocks.replace).toHaveBeenCalledWith("/dashboard/farmer"));
  });

  it("shows invalid credential errors", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(authClient.login).mockRejectedValue(new ApiError(401, "Invalid credentials or deactivated account."));
    render(<LoginForm />);
    await userEventInstance.type(screen.getByLabelText("Username"), "amina");
    await userEventInstance.type(screen.getByLabelText("Password"), "wrong");
    await userEventInstance.click(screen.getByRole("button", { name: "Sign in" }));
    expect(await screen.findByText("Invalid credentials or deactivated account.")).toBeInTheDocument();
  });

  it("validates missing fields", async () => {
    const userEventInstance = userEvent.setup();
    render(<LoginForm />);
    await userEventInstance.click(screen.getByRole("button", { name: "Sign in" }));
    expect(await screen.findByText("Username is required.")).toBeInTheDocument();
    expect(screen.getByText("Password is required.")).toBeInTheDocument();
    expect(authClient.login).not.toHaveBeenCalled();
  });

  it("disables duplicate submission while loading", async () => {
    const userEventInstance = userEvent.setup();
    let resolveLogin: (value: { user: typeof user }) => void = () => undefined;
    vi.mocked(authClient.login).mockReturnValue(new Promise((resolve) => { resolveLogin = resolve; }));
    render(<LoginForm />);
    await userEventInstance.type(screen.getByLabelText("Username"), "amina");
    await userEventInstance.type(screen.getByLabelText("Password"), "pass123");
    const button = screen.getByRole("button", { name: "Sign in" });
    await userEventInstance.click(button);
    expect(screen.getByRole("button", { name: "Signing in..." })).toBeDisabled();
    resolveLogin({ user });
    await waitFor(() => expect(mocks.replace).toHaveBeenCalledWith("/dashboard/farmer"));
  });

  it("shows session expired and signed out messages", () => {
    const { rerender } = render(<LoginForm expired />);
    expect(screen.getByText("Session expired")).toBeInTheDocument();
    rerender(<LoginForm loggedOut />);
    expect(screen.getByText("Signed out")).toBeInTheDocument();
  });
});