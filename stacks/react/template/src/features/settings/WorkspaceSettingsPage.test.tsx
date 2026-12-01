import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it } from "vitest";
import { renderApp } from "@/test/render";

// Reference settings page: save is enabled after a change and confirmed by a toast.
describe("WorkspaceSettingsPage", () => {
  it("saves a changed setting", async () => {
    const user = userEvent.setup();
    renderApp("/settings");
    const save = await screen.findByRole("button", { name: "Save changes" });
    expect(save).toBeDisabled();
    await user.click(screen.getByRole("switch", { name: "Assignment emails" }));
    await user.click(save);
    expect(await screen.findByText("Changes saved")).toBeInTheDocument();
    await waitFor(() => expect(screen.getByRole("button", { name: "Save changes" })).toBeDisabled());
  });
});
