import { screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it } from "vitest";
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

  describe("while the settings load", () => {
    afterEach(() => sessionStorage.removeItem("mock-scenario"));

    it("keeps the shape of the form page: sections and the footer, no table rows (UX-STATE-03)", async () => {
      sessionStorage.setItem("mock-scenario", JSON.stringify({ settings: "loading" }));
      const { container } = renderApp("/settings");
      expect(await screen.findByRole("status", { name: "Loading" })).toBeInTheDocument();
      expect(container.querySelectorAll('[data-slot="form-page-loading-section"]')).toHaveLength(3);
      expect(container.querySelectorAll('[data-slot="form-page-loading-footer"]')).toHaveLength(1);
      // every skeleton belongs to a section or the footer: no rows of a list
      const skeletons = Array.from(container.querySelectorAll('main [data-slot="skeleton"]'));
      expect(skeletons.length).toBeGreaterThan(0);
      for (const skeleton of skeletons) {
        expect(skeleton.closest('[data-slot="form-page-loading-section"], [data-slot="form-page-loading-footer"]')).not.toBeNull();
      }
    });
  });
});
