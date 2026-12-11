// Organisation tokens (ai-factory-core ADR-0031, ADR-0032, ADR-0113): tokens.css is generated from the
// managed design files, light and dark have the same names, and every text and focus pair
// meets WCAG 2.1 AA contrast in both modes, the primary blue and the exception tints included.
// @vitest-environment node
import { readFileSync } from "node:fs";
import { spring as motionSpring } from "motion";
import { describe, expect, it } from "vitest";
import {
  build,
  contrast,
  luminance,
  over,
  parseOklch,
  readDesign,
  renderCss,
  renderDtcg,
  renderMotion,
  springEasing,
  srgb,
} from "./scripts/tokens.mjs";

const tokens = readDesign();

// [foreground, background]: text must reach 4.5:1.
const TEXT_PAIRS: Array<[string, string]> = [
  ["foreground", "background"],
  ["card-foreground", "card"],
  ["popover-foreground", "popover"],
  ["primary-foreground", "primary"],
  ["secondary-foreground", "secondary"],
  ["muted-foreground", "background"],
  ["muted-foreground", "muted"],
  ["muted-foreground", "card"],
  ["accent-foreground", "accent"],
  ["destructive", "background"],
  ["destructive", "card"],
  ["success", "background"],
  ["warning", "background"],
  ["info", "background"],
  ["sidebar-foreground", "sidebar"],
  ["sidebar-primary-foreground", "sidebar-primary"],
  ["sidebar-accent-foreground", "sidebar-accent"],
];
// Text on the translucent surfaces of catalogue components at rest: [text, surface token,
// its opacity in light mode, in dark mode, background under it]. Extend this list when a
// catalogue component puts text on a new translucent surface.
const COMPOSITE_PAIRS: Array<[string, string, number, number, string]> = [
  ["destructive", "input", 0.5, 0.5, "background"], // invalid Input, Select, Textarea (bg-input/50)
  ["destructive", "input", 0.5, 0.5, "card"],
  ["destructive", "destructive", 0.1, 0.2, "background"], // Badge, Button (bg-destructive/10, dark:/20)
  ["destructive", "destructive", 0.1, 0.2, "card"],
  ["foreground", "input", 0.5, 0.5, "card"],
  ["muted-foreground", "input", 0.5, 0.5, "card"], // placeholders
  // The exception tint of StatusBadge and PriorityBadge (bg-<tone>/10, dark:/16), text in foreground.
  ["foreground", "destructive", 0.1, 0.16, "background"],
  ["foreground", "destructive", 0.1, 0.16, "card"],
  ["foreground", "warning", 0.1, 0.16, "background"],
  ["foreground", "warning", 0.1, 0.16, "card"],
];
// Non-text marks on a translucent surface must reach 3:1: [mark, surface token, its opacity in
// light mode, in dark mode, background under it]. The dot of a tinted status badge is its tone.
const MARK_PAIRS: Array<[string, string, number, number, string]> = [
  ["destructive", "destructive", 0.1, 0.16, "background"],
  ["destructive", "destructive", 0.1, 0.16, "card"],
  ["warning", "warning", 0.1, 0.16, "background"],
  ["warning", "warning", 0.1, 0.16, "card"],
];
// The focus indicator must reach 3:1 against the surfaces it appears on.
const FOCUS_PAIRS: Array<[string, string]> = [
  ["ring", "background"],
  ["ring", "card"],
  ["sidebar-ring", "sidebar"],
];

describe("contrast maths (reference values)", () => {
  const white = parseOklch("oklch(1 0 0)");
  const black = parseOklch("oklch(0 0 0)");
  // sRGB red #ff0000 is oklch(0.627955 0.257683 29.2339) (Björn Ottosson's OKLab reference)
  const red = parseOklch("oklch(0.627955 0.257683 29.2339)");

  it("converts OKLCH to sRGB", () => {
    for (const [value, expected] of [
      [white, [1, 1, 1]],
      [black, [0, 0, 0]],
      [red, [1, 0, 0]],
    ] as const) {
      srgb(value).forEach((channel: number, i: number) => expect(channel).toBeCloseTo(expected[i], 3));
    }
  });

  it("computes WCAG luminance and contrast", () => {
    expect(luminance(white)).toBeCloseTo(1, 4);
    expect(luminance(red)).toBeCloseTo(0.2126, 3);
    expect(contrast(white, black)).toBeCloseTo(21, 3);
    expect(contrast(red, white)).toBeCloseTo(4, 1); // #ff0000 on white is 3.998:1
  });

  it("composites a translucent colour over a background", () => {
    const halfBlack = over(black, 0.5, white);
    halfBlack.rgb.forEach((channel: number) => expect(channel).toBeCloseTo(0.5, 6));
    expect(luminance(halfBlack)).toBeCloseTo(0.214, 3); // sRGB 50 % grey
  });
});

describe("organisation tokens", () => {
  it("tokens.css is generated from the managed design files", () => {
    expect(readFileSync(new URL("./src/styles/tokens.css", import.meta.url), "utf8")).toBe(renderCss(tokens));
  });

  for (const mode of ["light", "dark"] as const) {
    it.each(TEXT_PAIRS)(`${mode}: %s on %s has at least 4.5:1`, (fg, bg) => {
      expect(contrast(tokens[mode][fg], tokens[mode][bg])).toBeGreaterThanOrEqual(4.5);
    });
    it.each(COMPOSITE_PAIRS)(`${mode}: %s on %s (%s light, %s dark) over %s has at least 4.5:1`, (fg, surface, light, dark, bg) => {
      const opacity = mode === "light" ? light : dark;
      const ground = over(tokens[mode][surface], opacity * (tokens[mode][surface].alpha ?? 1), tokens[mode][bg]);
      expect(contrast(tokens[mode][fg], ground)).toBeGreaterThanOrEqual(4.5);
    });
    it.each(MARK_PAIRS)(`${mode}: the %s mark on %s (%s light, %s dark) over %s has at least 3:1`, (fg, surface, light, dark, bg) => {
      const opacity = mode === "light" ? light : dark;
      const ground = over(tokens[mode][surface], opacity * (tokens[mode][surface].alpha ?? 1), tokens[mode][bg]);
      expect(contrast(tokens[mode][fg], ground)).toBeGreaterThanOrEqual(3);
    });
    it.each(FOCUS_PAIRS)(`${mode}: %s on %s has at least 3:1`, (fg, bg) => {
      expect(contrast(tokens[mode][fg], tokens[mode][bg])).toBeGreaterThanOrEqual(3);
    });
  }

  it("motion.ts is generated from the managed motion tokens", () => {
    expect(readFileSync(new URL("./src/styles/motion.ts", import.meta.url), "utf8")).toBe(renderMotion(tokens));
  });

  it("rejects a colour without a dark value", () => {
    const design = { colors: { background: "oklch(1 0 0)", brand: "oklch(0.5 0.2 30)" }, typography: {}, rounded: {} };
    const dark = { color: { background: { $type: "color", $value: parseOklch("oklch(0.1 0 0)") } } };
    expect(() => build(design, dark, {})).toThrow(/same names.*brand/);
  });

  it("generates the motion tokens, the duration utilities and reduced motion", () => {
    const css = renderCss(tokens);
    for (const name of ["instant", "fast", "surface"]) {
      expect(css).toContain(`--motion-duration-${name}:`);
      expect(css).toContain(`@utility duration-${name} {`);
    }
    for (const name of ["standard", "enter", "exit"]) expect(css).toContain(`--ease-${name}: cubic-bezier(`);
    expect(css).toMatch(/@media \(prefers-reduced-motion: reduce\)[\s\S]*--tw-enter-scale: 1 !important/);
    for (const name of ["surface", "small"]) {
      expect(css).toMatch(new RegExp(`--ease-spring-${name}: linear\\(0, [^)]*, 1\\);`));
      expect(css).toContain(`--motion-duration-spring-${name}:`);
      expect(css).toContain(`@utility duration-spring-${name} {`);
    }
  });

  // The CSS spring easing (toast, sidebar) and the motion springs (dialogs, rows) are one curve.
  it.each([
    [320, 0.16],
    [260, 0.12],
    [400, 0.3],
    [180, 0.5],
  ])("the CSS spring of %s ms and bounce %s equals motion's spring", (visualDuration, bounce) => {
    const { duration, easing } = springEasing(visualDuration, bounce);
    expect(`${duration}ms ${easing}`).toBe(motionSpring(visualDuration / 1000, bounce).toString());
  });

  it("uses the spring tokens for the CSS easings and the motion values", () => {
    for (const [name, value] of tokens.springs as Array<[string, { visualDuration: number; bounce: number }]>) {
      const { duration, easing } = springEasing(value.visualDuration, value.bounce);
      expect(renderCss(tokens)).toContain(`--ease-spring-${name}: ${easing};`);
      expect(renderCss(tokens)).toContain(`--motion-duration-spring-${name}: ${duration}ms;`);
      expect(renderMotion(tokens)).toContain(
        `${name}: { type: "spring", visualDuration: ${value.visualDuration / 1000}, bounce: ${value.bounce} },`,
      );
    }
  });

  it("rejects a spring that is not underdamped", () => {
    const motion = JSON.parse(readFileSync(new URL("../.factory/design/tokens/motion.tokens.json", import.meta.url), "utf8"));
    motion.spring.small.bounce.$value = 0;
    const design = { colors: {}, typography: { body: { fontFamily: "Geist", fontSize: "13px", lineHeight: "20px", fontWeight: 400 } }, rounded: { lg: "8px" }, spacing: { "1": "4px" } };
    expect(() => build(design, { color: {} }, motion)).toThrow(/spring\.small\.bounce/);
  });

  it("exports every token to DTCG in light and dark", () => {
    const dtcg = renderDtcg(tokens);
    expect(Object.keys(dtcg.dark.color)).toEqual(Object.keys(dtcg.light.color));
    expect(dtcg.light.color.background.$value).toEqual({ colorSpace: "oklch", components: [1, 0, 0] });
    expect(Object.keys(dtcg.duration)).toEqual(["instant", "fast", "surface"]);
    expect(Object.keys(dtcg.easing)).toEqual(["standard", "enter", "exit"]);
    expect(dtcg.spring.surface.visualDuration.$value).toEqual({ value: 320, unit: "ms" });
    expect(dtcg.spring.surface.bounce).toEqual({ $type: "number", $value: 0.16 });
    expect(dtcg.typography.sm.$value.fontSize).toEqual({ value: 13, unit: "px" });
    expect(Object.keys(dtcg.spacing)).toEqual(tokens.spacing.map((entry: unknown[]) => entry[0]));
    expect(dtcg.spacing["4"].$value).toEqual({ value: 16, unit: "px" });
    expect(Object.keys(dtcg.radius)).toEqual(tokens.rounded.map((entry: unknown[]) => entry[0]));
  });
});
