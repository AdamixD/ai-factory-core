import { createMemoryHistory, createRootRoute, createRoute, createRouter, Outlet, RouterProvider } from "@tanstack/react-router";
import { render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import type { ReactNode } from "react";
import { describe, expect, it, vi } from "vitest";
import { z } from "zod";
import { Toaster } from "@/components/ui/toast";
import { LocaleProvider } from "../i18n";
import { FormInput, FormPage, FormPageLoading, FormSection, FormSwitch, SettingsPage, type SubmitResult } from ".";

// The form page and settings blocks (spec 063 FR-004, US3; UX standard UX-FORM-*).

const schema = z.object({
  title: z.string().trim().min(1, "Enter a title"),
  estimate: z
    .string()
    .trim()
    .min(1, "Enter the estimate in hours")
    .pipe(z.coerce.number<string>("Enter the estimate as a number").min(1, "The estimate must be at least 1 hour").max(80, "The estimate must be 80 hours or less")),
  note: z.string().optional(),
});

async function show(page: ReactNode) {
  const root = createRootRoute({ component: () => <Outlet /> });
  const form = createRoute({ getParentRoute: () => root, path: "/", component: () => <>{page}</> });
  const other = createRoute({ getParentRoute: () => root, path: "/elsewhere", component: () => <h1>Elsewhere</h1> });
  const router = createRouter({ routeTree: root.addChildren([form, other]), history: createMemoryHistory({ initialEntries: ["/"] }) });
  render(
    <LocaleProvider locale="en">
      <Toaster>
        <RouterProvider router={router} />
      </Toaster>
    </LocaleProvider>,
  );
  await screen.findByRole("button", { name: /Create task|Save changes/ });
  return router;
}

function TaskForm({ onSubmit, onSuccess }: { onSubmit: (values: z.output<typeof schema>) => Promise<SubmitResult | void> | void; onSuccess?: () => void }) {
  return (
    <FormPage schema={schema} defaultValues={{ title: "", estimate: "", note: "" }} onSubmit={onSubmit} onSuccess={onSuccess} submitLabel="Create task">
      <FormSection title="Task" description="What needs doing.">
        <FormInput name="title" label="Title" />
        <FormInput name="estimate" label="Estimate in hours" numeric width="short" description="For example, 4" />
        <FormInput name="note" label="Note" optional />
      </FormSection>
    </FormPage>
  );
}

describe("FormPage", () => {
  it("lists every error in a focused summary with links, and next to each field", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();
    await show(<TaskForm onSubmit={onSubmit} />);
    await user.click(screen.getByRole("button", { name: "Create task" }));
    const summary = await screen.findByRole("heading", { name: "There is a problem" });
    const box = summary.parentElement as HTMLElement;
    await waitFor(() => expect(box).toHaveFocus());
    expect(within(box).getAllByRole("link").map((link) => link.textContent)).toEqual(["Enter a title", "Enter the estimate in hours"]);
    expect(screen.getByLabelText("Title")).toHaveAttribute("aria-invalid", "true");
    expect(screen.getByLabelText("Title")).toHaveAccessibleDescription("Error: Enter a title");
    expect(onSubmit).not.toHaveBeenCalled();
    expect(document.querySelector("form")).toHaveAttribute("novalidate"); // no browser validation bubbles

    await user.click(within(box).getByRole("link", { name: "Enter the estimate in hours" }));
    expect(screen.getByLabelText("Estimate in hours")).toHaveFocus();
  });

  it("validates on submit, then clears an error as the field is corrected", async () => {
    const user = userEvent.setup();
    await show(<TaskForm onSubmit={vi.fn()} />);
    await user.type(screen.getByLabelText("Title"), "x");
    await user.clear(screen.getByLabelText("Title"));
    await user.tab();
    expect(screen.queryByText("There is a problem")).not.toBeInTheDocument(); // nothing before the submit
    await user.click(screen.getByRole("button", { name: "Create task" }));
    expect(await screen.findByRole("link", { name: "Enter a title" })).toBeInTheDocument();
    await user.type(screen.getByLabelText("Title"), "Plan");
    await waitFor(() => expect(screen.getByLabelText("Title")).not.toHaveAttribute("aria-invalid"));
    expect(screen.queryByRole("link", { name: "Enter a title" })).not.toBeInTheDocument();
  });

  it("explains an out-of-range value and marks optional fields", async () => {
    const user = userEvent.setup();
    await show(<TaskForm onSubmit={vi.fn()} />);
    expect(screen.getByText("(optional)")).toBeInTheDocument();
    await user.type(screen.getByLabelText("Title"), "Plan");
    await user.type(screen.getByLabelText("Estimate in hours"), "120");
    await user.click(screen.getByRole("button", { name: "Create task" }));
    expect(await screen.findByRole("link", { name: "The estimate must be 80 hours or less" })).toBeInTheDocument();
  });

  it("shows errors from the API on their fields and keeps the values", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn(async () => ({ fieldErrors: { title: "A task with this title exists" } }));
    await show(<TaskForm onSubmit={onSubmit} />);
    await user.type(screen.getByLabelText("Title"), "Plan");
    await user.type(screen.getByLabelText("Estimate in hours"), "4");
    await user.click(screen.getByRole("button", { name: "Create task" }));
    expect(await screen.findByRole("link", { name: "A task with this title exists" })).toBeInTheDocument();
    expect(screen.getByLabelText("Title")).toHaveValue("Plan");
    expect(screen.getByLabelText("Estimate in hours")).toHaveValue("4");
    expect(onSubmit).toHaveBeenCalledWith({ title: "Plan", estimate: 4, note: "" });
  });

  it("reports a save that throws in the summary and keeps the values", async () => {
    const user = userEvent.setup();
    await show(<TaskForm onSubmit={vi.fn(async () => Promise.reject(new Error("offline")))} />);
    await user.type(screen.getByLabelText("Title"), "Plan");
    await user.type(screen.getByLabelText("Estimate in hours"), "4");
    await user.click(screen.getByRole("button", { name: "Create task" }));
    expect(await screen.findByText("The changes could not be saved. Try again.")).toBeInTheDocument();
    expect(screen.getByLabelText("Title")).toHaveValue("Plan");
  });

  it("shows the pending state and submits once", async () => {
    const user = userEvent.setup();
    let finish: () => void = () => undefined;
    const onSubmit = vi.fn(() => new Promise<void>((resolve) => (finish = resolve)));
    await show(<TaskForm onSubmit={onSubmit} />);
    await user.type(screen.getByLabelText("Title"), "Plan");
    await user.type(screen.getByLabelText("Estimate in hours"), "4");
    await user.click(screen.getByRole("button", { name: "Create task" }));
    const pending = await screen.findByRole("button", { name: "Saving…" });
    expect(pending).toBeDisabled();
    await user.click(pending);
    finish();
    await screen.findByRole("button", { name: "Create task" });
    expect(onSubmit).toHaveBeenCalledTimes(1);
  });

  it("asks before leaving with unsaved changes", async () => {
    const user = userEvent.setup();
    const router = await show(<TaskForm onSubmit={vi.fn()} />);
    await user.type(screen.getByLabelText("Title"), "Draft");
    void router.navigate({ to: "/elsewhere" as never });
    const dialog = await screen.findByRole("alertdialog", { name: "Leave without saving?" });
    await user.click(within(dialog).getByRole("button", { name: "Stay on this page" }));
    await waitFor(() => expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument());
    expect(screen.getByLabelText("Title")).toHaveValue("Draft");

    void router.navigate({ to: "/elsewhere" as never });
    await user.click(within(await screen.findByRole("alertdialog")).getByRole("button", { name: "Leave without saving" }));
    expect(await screen.findByRole("heading", { name: "Elsewhere" })).toBeInTheDocument();
  });

  it("does not ask after a successful save", async () => {
    const user = userEvent.setup();
    const holder: { router?: Awaited<ReturnType<typeof show>> } = {};
    holder.router = await show(<TaskForm onSubmit={vi.fn()} onSuccess={() => void holder.router?.navigate({ to: "/elsewhere" as never })} />);
    await user.type(screen.getByLabelText("Title"), "Plan");
    await user.type(screen.getByLabelText("Estimate in hours"), "4");
    await user.click(screen.getByRole("button", { name: "Create task" }));
    expect(await screen.findByRole("heading", { name: "Elsewhere" })).toBeInTheDocument();
    expect(screen.queryByRole("alertdialog")).not.toBeInTheDocument();
  });
});

describe("SettingsPage", () => {
  const settings = z.object({ name: z.string().min(1, "Enter a name"), digest: z.boolean() });

  it("enables saving only after a change and confirms the save by a toast", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn();
    await show(
      <SettingsPage schema={settings} defaultValues={{ name: "Formula Maker", digest: false }} onSubmit={onSubmit}>
        <FormSection title="General">
          <FormInput name="name" label="Name" />
          <FormSwitch name="digest" label="Daily digest" />
        </FormSection>
      </SettingsPage>,
    );
    const save = screen.getByRole("button", { name: "Save changes" });
    expect(save).toBeDisabled();
    expect(save).toHaveAccessibleDescription("No changes to save"); // the reason, next to it
    await user.click(screen.getByRole("switch", { name: "Daily digest" }));
    expect(save).toBeEnabled();
    await user.click(save);
    expect(await screen.findByText("Changes saved")).toBeInTheDocument();
    expect(onSubmit).toHaveBeenCalledWith({ name: "Formula Maker", digest: true });
    await waitFor(() => expect(screen.getByRole("button", { name: "Save changes" })).toBeDisabled());
  });
});

describe("FormPageLoading", () => {
  it("keeps the shape of a form page while loading: sections and the footer, announced once (UX-STATE-03)", () => {
    const { container } = render(
      <LocaleProvider locale="en">
        <FormPageLoading sections={2} />
      </LocaleProvider>,
    );
    expect(screen.getAllByRole("status")).toHaveLength(1);
    expect(screen.getByRole("status", { name: "Loading" })).toBeInTheDocument();
    expect(container.querySelectorAll('[data-slot="form-page-loading-section"]')).toHaveLength(2);
    expect(container.querySelectorAll('[data-slot="form-page-loading-footer"]')).toHaveLength(1);
  });
});
