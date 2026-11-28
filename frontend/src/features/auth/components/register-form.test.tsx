import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api/errors";
import { authClient } from "@/lib/auth/client";
import { RegisterForm } from "./register-form";

const mocks = vi.hoisted(() => ({ replace: vi.fn(), refresh: vi.fn() }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: mocks.replace, refresh: mocks.refresh }) }));
vi.mock("@/lib/auth/client", () => ({ authClient: { register: vi.fn() } }));

const farmer = {
  id: "user-1", username: "amina", email: "amina@example.com", role: "farmer" as const,
  phone: "+23277000000", full_name: "Amina Kamara", district: "Eastern", is_active: true,
};

async function fillValidForm(userEventInstance: ReturnType<typeof userEvent.setup>) {
  await userEventInstance.type(screen.getByLabelText("Username"), "amina");
  await userEventInstance.type(screen.getByLabelText("Email address"), "amina@example.com");
  await userEventInstance.type(screen.getByLabelText("Full name"), "Amina Kamara");
  await userEventInstance.type(screen.getByLabelText("Phone number"), "+23277000000");
  await userEventInstance.type(screen.getByLabelText("District"), "Eastern");
  await userEventInstance.type(screen.getByLabelText("Password"), "pass123");
  await userEventInstance.type(screen.getByLabelText("Confirm password"), "pass123");
}

describe("RegisterForm", () => {
  it("submits farmer registration and continues to farmer onboarding", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(authClient.register).mockResolvedValue({ user: farmer });
    render(<RegisterForm />);
    await fillValidForm(userEventInstance);
    await userEventInstance.click(screen.getByRole("button", { name: "Create account" }));
    await waitFor(() => expect(authClient.register).toHaveBeenCalledWith(expect.objectContaining({
      username: "amina", email: "amina@example.com", role: "farmer", full_name: "Amina Kamara", district: "Eastern",
    })));
    await waitFor(() => expect(mocks.replace).toHaveBeenCalledWith("/onboarding/farmer"));
  });

  it("continues business-capable buyer registration to buyer onboarding", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(authClient.register).mockResolvedValue({ user: { ...farmer, role: "buyer" } });
    render(<RegisterForm />);
    await fillValidForm(userEventInstance);
    await userEventInstance.selectOptions(screen.getByLabelText("Account type"), "buyer");
    await userEventInstance.click(screen.getByRole("button", { name: "Create account" }));
    await waitFor(() => expect(mocks.replace).toHaveBeenCalledWith("/onboarding/buyer?welcome=1"));
  });

  it("continues transporter registration to transporter profile setup", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(authClient.register).mockResolvedValue({ user: { ...farmer, role: "transporter" } });
    render(<RegisterForm />);
    await fillValidForm(userEventInstance);
    await userEventInstance.selectOptions(screen.getByLabelText("Account type"), "transporter");
    await userEventInstance.click(screen.getByRole("button", { name: "Create account" }));
    await waitFor(() => expect(mocks.replace).toHaveBeenCalledWith("/onboarding/transporter"));
  });

  it("does not expose administrator registration", () => {
    render(<RegisterForm />);
    expect(screen.queryByRole("option", { name: "Administrator" })).not.toBeInTheDocument();
    expect(screen.getByRole("option", { name: "Farmer" })).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "Buyer" })).toBeInTheDocument();
    expect(screen.getByRole("option", { name: "Transporter" })).toBeInTheDocument();
  });

  it("validates invalid email and password mismatch", async () => {
    const userEventInstance = userEvent.setup();
    render(<RegisterForm />);
    await userEventInstance.type(screen.getByLabelText("Email address"), "not-an-email");
    await userEventInstance.type(screen.getByLabelText("Password"), "pass123");
    await userEventInstance.type(screen.getByLabelText("Confirm password"), "different");
    await userEventInstance.click(screen.getByRole("button", { name: "Create account" }));
    expect(await screen.findByText("Enter a valid email address.")).toBeInTheDocument();
    expect(screen.getByText("Passwords do not match.")).toBeInTheDocument();
    expect(authClient.register).not.toHaveBeenCalled();
  });

  it("shows backend field validation for duplicate email", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(authClient.register).mockRejectedValue(new ApiError(400, "Please correct the highlighted fields.", {
      error: "Please correct the highlighted fields.",
      fields: { email: ["Email 'amina@example.com' is already registered"] },
    }));
    render(<RegisterForm />);
    await fillValidForm(userEventInstance);
    await userEventInstance.click(screen.getByRole("button", { name: "Create account" }));
    expect(await screen.findByText("Email 'amina@example.com' is already registered")).toBeInTheDocument();
    expect(screen.getByText("Please correct the highlighted fields.")).toBeInTheDocument();
  });

  it("requires missing registration fields", async () => {
    const userEventInstance = userEvent.setup();
    render(<RegisterForm />);
    await userEventInstance.click(screen.getByRole("button", { name: "Create account" }));
    expect(await screen.findByText("Username is required.")).toBeInTheDocument();
    expect(screen.getByText("Email is required.")).toBeInTheDocument();
    expect(authClient.register).not.toHaveBeenCalled();
  });
});
