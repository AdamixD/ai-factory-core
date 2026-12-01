import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import { ConfirmDialog } from "./confirm-dialog";
import { LocaleProvider } from "./i18n";

// The confirm dialog block (spec 063 FR-002, UX-ACT-03).
function show(onConfirm: () => Promise<void> | void, onOpenChange = vi.fn()) {
  render(
    <LocaleProvider locale="en">
      <ConfirmDialog
        open
        onOpenChange={onOpenChange}
        title="Delete 2 tasks?"
        description="This cannot be undone."
        confirmLabel="Delete 2 tasks"
        destructive
        onConfirm={onConfirm}
      />
    </LocaleProvider>,
  );
  return onOpenChange;
}

describe("ConfirmDialog", () => {
  it("runs the action once and closes when it succeeds", async () => {
    const onConfirm = vi.fn(async () => undefined);
    const onOpenChange = show(onConfirm);
    await userEvent.click(screen.getByRole("button", { name: "Delete 2 tasks" }));
    await waitFor(() => expect(onOpenChange).toHaveBeenCalledWith(false));
    expect(onConfirm).toHaveBeenCalledTimes(1);
  });

  it("keeps the dialog open and says so when the action fails", async () => {
    const onOpenChange = show(async () => Promise.reject(new Error("offline")));
    await userEvent.click(screen.getByRole("button", { name: "Delete 2 tasks" }));
    expect(await screen.findByRole("alert")).toHaveTextContent("The action could not be completed. Try again or cancel.");
    expect(onOpenChange).not.toHaveBeenCalledWith(false);
  });
});
