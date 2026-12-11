import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it } from "vitest";
import { type IssueType, type Priority, PriorityBadge, StatusBadge, type StatusTone, TypeIcon } from ".";

// The status parts of the data table and the colour budget (ai-factory-core ADR-0113, #642): a tinted
// background only for an exception (destructive, warning), a dot for what is happening or
// settled, priorities P0 and P1 tinted without a dot, and grey issue-type icons with a name.

afterEach(cleanup);

const TONES: StatusTone[] = ["neutral", "info", "success", "warning", "destructive"];

function badge(label: string): HTMLElement {
  return screen.getByText(label).closest("[data-slot=badge]") as HTMLElement;
}

describe("StatusBadge", () => {
  it.each(TONES)("shows its label and a dot in the tone %s", (tone) => {
    render(<StatusBadge label={`Status ${tone}`} tone={tone} />);
    const element = badge(`Status ${tone}`);
    expect(element).toHaveTextContent(`Status ${tone}`);
    const dot = element.querySelector("span[aria-hidden]");
    expect(dot).toHaveClass(tone === "neutral" ? "bg-muted-foreground" : `bg-${tone}`);
  });

  it("tints only an exception (aesthetic rule E10)", () => {
    render(
      <>
        {TONES.map((tone) => (
          <StatusBadge key={tone} label={tone} tone={tone} />
        ))}
      </>,
    );
    for (const tone of ["destructive", "warning"] as const) {
      expect(badge(tone)).toHaveClass(`bg-${tone}/10`, `dark:bg-${tone}/16`, `border-${tone}/38`, "text-foreground");
    }
    for (const tone of ["neutral", "info", "success"] as const) {
      expect(badge(tone)).toHaveClass("border-border");
      expect(badge(tone).className).not.toMatch(/\bbg-(destructive|warning|info|success)\//);
    }
  });
});

describe("PriorityBadge", () => {
  it.each(["P0", "P1"] as Priority[])("tints %s with the destructive tone and no dot", (priority) => {
    render(<PriorityBadge priority={priority} />);
    const element = badge(priority);
    expect(element).toHaveClass("bg-destructive/10", "dark:bg-destructive/16", "border-destructive/38", "text-foreground");
    expect(element.querySelector("span[aria-hidden]")).toBeNull();
  });

  it.each(["P2", "P3"] as Priority[])("draws %s as an outline badge", (priority) => {
    render(<PriorityBadge priority={priority} />);
    const element = badge(priority);
    expect(element).toHaveClass("border-border");
    expect(element.className).not.toMatch(/\bbg-destructive\//);
    expect(element.querySelector("span[aria-hidden]")).toBeNull();
  });
});

describe("TypeIcon", () => {
  const TYPES: Array<[IssueType, string]> = [
    ["epic", "Epic"],
    ["story", "User Story"],
    ["task", "Task"],
    ["bug", "Bug"],
  ];

  it.each(TYPES)("names the %s icon and draws it grey", (type, label) => {
    render(<TypeIcon type={type} label={label} />);
    const icon = screen.getByRole("img", { name: label });
    expect(icon).toHaveClass("text-muted-foreground", "size-3");
  });

  it("draws a different icon for each type", () => {
    render(
      <>
        {TYPES.map(([type, label]) => (
          <TypeIcon key={type} type={type} label={label} />
        ))}
      </>,
    );
    const shapes = TYPES.map(([, label]) => screen.getByRole("img", { name: label }).innerHTML);
    expect(new Set(shapes).size).toBe(TYPES.length);
  });
});
