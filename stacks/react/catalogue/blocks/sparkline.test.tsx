import { render } from "@testing-library/react";
import { beforeAll, describe, expect, it } from "vitest";
import { isolated, Sparkline } from "./sparkline";

// The sparkline block (spec 643 contracts/catalogue-parts.md): decoration only, nothing for fewer
// than two values. jsdom has no layout, so the chart's size observer gets a stub.
beforeAll(() => {
  globalThis.ResizeObserver ??= class {
    observe() {}
    unobserve() {}
    disconnect() {}
  } as unknown as typeof ResizeObserver;
});

describe("Sparkline", () => {
  it("is hidden from screen readers", () => {
    const { container } = render(<Sparkline data={[1, null, 3, 2]} />);
    const chart = container.querySelector("[data-slot='sparkline']");
    expect(chart).not.toBeNull();
    expect(chart).toHaveAttribute("aria-hidden", "true");
    expect(container.querySelector("[tabindex]")).toBeNull();
  });

  it("draws nothing with fewer than two values", () => {
    for (const data of [[], [4], [null, 4, null]]) {
      const { container } = render(<Sparkline data={data} />);
      expect(container).toBeEmptyDOMElement();
    }
  });

  it("draws a dot only for a value no line reaches", () => {
    // jsdom lays out no SVG, so the rule is checked directly: a value between two gaps, or at an end beside a gap
    const data = [1, null, 3, null, 2, 4];
    expect(data.map((_, index) => isolated(data, index))).toEqual([true, false, true, false, false, false]);
  });

  it("takes the size of its caller", () => {
    const { container } = render(<Sparkline data={[1, 2]} className="h-6 w-24" />);
    expect(container.querySelector("[data-slot='sparkline']")).toHaveClass("h-6", "w-24");
  });
});
