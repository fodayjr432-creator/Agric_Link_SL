import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { ApiError } from "@/lib/api/errors";
import { browserApiRequest } from "@/lib/api/browser";
import { OnboardingFarmerForm } from "./onboarding-farmer-form";
import { OnboardingBuyerForm } from "./onboarding-buyer-form";

const mocks = vi.hoisted(() => ({ replace: vi.fn(), refresh: vi.fn() }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: mocks.replace, refresh: mocks.refresh }) }));
vi.mock("@/lib/api/browser", () => ({ browserApiRequest: vi.fn() }));

describe("role onboarding forms", () => {
  it("submits farmer profile completion and redirects to the farmer dashboard", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(browserApiRequest).mockResolvedValue({});
    render(<OnboardingFarmerForm initialProfile={null} />);
    await userEventInstance.type(screen.getByLabelText("Farm location"), "Kailahun Village");
    await userEventInstance.type(screen.getByLabelText("Farm size (hectares)"), "2.5");
    await userEventInstance.type(screen.getByLabelText("Community"), "Kailahun");
    await userEventInstance.click(screen.getByRole("button", { name: "Complete farmer profile" }));
    await waitFor(() => expect(browserApiRequest).toHaveBeenCalledWith("/farmers/profile", expect.objectContaining({ method: "POST" })));
    const body = JSON.parse((vi.mocked(browserApiRequest).mock.calls[0][1] as RequestInit).body as string);
    expect(body).toEqual({ farm_location: "Kailahun Village", farm_size_hectares: 2.5, community: "Kailahun" });
    await waitFor(() => expect(mocks.replace).toHaveBeenCalledWith("/dashboard/farmer"));
  });

  it("submits business buyer profile completion and redirects to the buyer dashboard", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(browserApiRequest).mockResolvedValue({});
    render(<OnboardingBuyerForm initialProfile={null} />);
    await userEventInstance.selectOptions(screen.getByLabelText("Buyer type"), "business");
    await userEventInstance.type(screen.getByLabelText("Business name"), "AgroImport Ltd");
    await userEventInstance.click(screen.getByRole("button", { name: "Complete buyer profile" }));
    await waitFor(() => expect(browserApiRequest).toHaveBeenCalledWith("/buyers/profile", expect.objectContaining({ method: "POST" })));
    const body = JSON.parse((vi.mocked(browserApiRequest).mock.calls[0][1] as RequestInit).body as string);
    expect(body).toEqual({ buyer_type: "business", business_name: "AgroImport Ltd" });
    await waitFor(() => expect(mocks.replace).toHaveBeenCalledWith("/dashboard/buyer"));
  });

  it("shows backend validation errors when profile creation fails", async () => {
    const userEventInstance = userEvent.setup();
    vi.mocked(browserApiRequest).mockRejectedValue(new ApiError(400, "Please correct the highlighted fields.", {
      farm_location: ["Farm location is required."],
    }));
    render(<OnboardingFarmerForm initialProfile={null} />);
    await userEventInstance.type(screen.getByLabelText("Farm location"), "Kailahun");
    await userEventInstance.click(screen.getByRole("button", { name: "Complete farmer profile" }));
    expect(await screen.findByText("Farm location is required.")).toBeInTheDocument();
    expect(screen.getByText("Please correct the highlighted fields.")).toBeInTheDocument();
    expect(mocks.replace).not.toHaveBeenCalled();
  });
});