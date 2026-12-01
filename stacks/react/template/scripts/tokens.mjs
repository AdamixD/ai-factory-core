// Organisation design tokens (ai-factory-core ADR-0031, ADR-0032): src/styles/tokens.css is
// generated from the managed files in ../.factory/design/ – DESIGN.md (light colours in OKLCH,
// typography, radii, spacing) and the DTCG sidecars tokens/dark.tokens.json (dark colours)
// and tokens/motion.tokens.json (durations, easing curves, springs). src/styles/motion.ts holds
// the same motion values for the `motion` library inside the catalogue. A product has no
// tokens of its own.
//
//   node scripts/tokens.mjs            write src/styles/tokens.css and motion.ts (npm run tokens)
//   node scripts/tokens.mjs --check    fail when either differs or DESIGN.md has lint errors
//   node scripts/tokens.mjs --dtcg F   write the merged tokens to F in the DTCG format
import { execFileSync } from "node:child_process";
import { readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath, pathToFileURL } from "node:url";
import { parse } from "yaml";

const web = fileURLToPath(new URL("..", import.meta.url));
const DESIGN = "../.factory/design";
const TARGET = "src/styles/tokens.css";
const MOTION_TARGET = "src/styles/motion.ts";
const SANS_FALLBACK = ["ui-sans-serif", "system-ui", "sans-serif"];
const MONO = ["ui-monospace", "SFMono-Regular", "Menlo", "Consolas", "Liberation Mono", "monospace"];
// CSS font-family list: names with a space are quoted, generic families are not.
const cssFamilies = (names) => names.map((n) => (n.includes(" ") ? `"${n}"` : n)).join(", ");
const DURATIONS = ["instant", "fast", "surface"];
const EASINGS = ["standard", "enter", "exit"];
const SPRINGS = ["surface", "small"];
const OKLCH = /^oklch\(\s*([\d.]+)\s+([\d.]+)\s+([\d.]+)\s*(?:\/\s*([\d.]+)(%?)\s*)?\)$/;

// ---- reading -------------------------------------------------------------------------------

export function parseOklch(text) {
  const match = OKLCH.exec(String(text).trim());
  if (!match) throw new Error(`not an OKLCH colour: ${text}`);
  const [, l, c, h, alpha, percent] = match;
  const colour = { colorSpace: "oklch", components: [Number(l), Number(c), Number(h)] };
  if (alpha !== undefined) colour.alpha = percent ? Number(alpha) / 100 : Number(alpha);
  return colour;
}

function px(value, where) {
  const match = /^(\d+(?:\.\d+)?)px$/.exec(String(value));
  if (!match) throw new Error(`${where}: expected a px value, got ${value}`);
  return Number(match[1]);
}

export function readDesign(root = DESIGN, cwd = web) {
  const read = (rel) => readFileSync(new URL(rel, pathToFileURL(`${cwd}/${root}/`)), "utf8");
  const text = read("DESIGN.md");
  const front = /^---\n([\s\S]*?)\n---/.exec(text);
  if (!front) throw new Error(`${root}/DESIGN.md has no YAML frontmatter`);
  const design = parse(front[1]);
  const dark = JSON.parse(read("tokens/dark.tokens.json"));
  const motion = JSON.parse(read("tokens/motion.tokens.json"));
  return build(design, dark, motion);
}

export function build(design, dark, motion) {
  const light = Object.fromEntries(
    Object.entries(design.colors ?? {}).map(([name, value]) => [name, parseOklch(value)]),
  );
  const darkColours = Object.fromEntries(
    Object.entries(dark.color ?? {}).map(([name, token]) => {
      if (token.$type !== "color" || token.$value?.colorSpace !== "oklch") {
        throw new Error(`dark.tokens.json: color.${name} must be a DTCG colour in OKLCH`);
      }
      return [name, token.$value];
    }),
  );
  const missing = Object.keys(light).filter((n) => !(n in darkColours));
  const extra = Object.keys(darkColours).filter((n) => !(n in light));
  if (missing.length || extra.length) {
    throw new Error(
      `light and dark colours must have the same names (dark lacks: ${missing.join(", ") || "-"}; ` +
        `only in dark: ${extra.join(", ") || "-"})`,
    );
  }
  const typography = Object.entries(design.typography ?? {}).map(([name, t]) => ({
    name,
    family: t.fontFamily,
    size: px(t.fontSize, `typography.${name}.fontSize`),
    lineHeight: px(t.lineHeight, `typography.${name}.lineHeight`),
    weight: Number(t.fontWeight),
  }));
  const families = new Set(typography.map((t) => t.family));
  if (families.size !== 1 || !typography[0]?.family) {
    throw new Error("typography: every entry must name the same fontFamily (one organisation font)");
  }
  const rounded = Object.entries(design.rounded ?? {}).map(([name, v]) => [name, px(v, `rounded.${name}`)]);
  if (!rounded.some(([name]) => name === "lg")) throw new Error("rounded.lg is required: it is --radius");
  const unit = px(design.spacing?.["1"], "spacing.1");
  const spacing = Object.entries(design.spacing ?? {}).map(([name, value]) => {
    if (px(value, `spacing.${name}`) !== unit * Number(name)) {
      throw new Error(`spacing.${name} must be ${unit * Number(name)}px (a multiple of spacing.1)`);
    }
    return [name, unit * Number(name)];
  });
  const durations = DURATIONS.map((name) => {
    const token = motion.duration?.[name];
    if (token?.$type !== "duration" || token.$value?.unit !== "ms") {
      throw new Error(`motion.tokens.json: duration.${name} must be a DTCG duration in ms`);
    }
    return [name, token.$value.value];
  });
  const easings = EASINGS.map((name) => {
    const token = motion.easing?.[name];
    if (token?.$type !== "cubicBezier" || !Array.isArray(token.$value) || token.$value.length !== 4) {
      throw new Error(`motion.tokens.json: easing.${name} must be a DTCG cubicBezier`);
    }
    return [name, token.$value];
  });
  const springs = SPRINGS.map((name) => {
    const token = motion.spring?.[name];
    const visual = token?.visualDuration;
    const bounce = token?.bounce;
    if (visual?.$type !== "duration" || visual.$value?.unit !== "ms" || bounce?.$type !== "number") {
      throw new Error(`motion.tokens.json: spring.${name} needs visualDuration (DTCG duration in ms) and bounce (number)`);
    }
    if (!(bounce.$value > 0 && bounce.$value < 1)) {
      throw new Error(`motion.tokens.json: spring.${name}.bounce must be between 0 and 1 (an underdamped spring)`);
    }
    return [name, { visualDuration: visual.$value.value, bounce: bounce.$value, ...springEasing(visual.$value.value, bounce.$value) }];
  });
  return { light, dark: darkColours, typography, family: typography[0].family, rounded, unit, spacing, durations, easings, springs };
}

// ---- springs -------------------------------------------------------------------------------

/**
 * A spring from rest at 0 to 1 with `motion`'s visual-duration and bounce parameterisation
 * (motion-dom spring generator: mass 1, stiffness (2π / (1.2 · visualDuration))², damping ratio
 * 1 − bounce, 0 < bounce < 1), sampled as a CSS `linear()` easing over the time the spring needs to settle, the
 * way `motion` renders it for the browser. tokens.rules.test.ts compares it with `motion`.
 */
export function springEasing(visualDurationMs, bounce) {
  const ratio = Math.max(1 - bounce, 0.05);
  const undamped = (2 * Math.PI) / ((visualDurationMs / 1000) * 1.2) / 1000; // rad per ms
  const decay = ratio * undamped;
  const angular = undamped * Math.sqrt(1 - ratio * ratio);
  const amplitude = decay / angular;
  const position = (t) => 1 - Math.exp(-decay * t) * (amplitude * Math.sin(angular * t) + Math.cos(angular * t));
  const velocity = (t) => {
    const envelope = Math.exp(-decay * t);
    const sinC = decay * amplitude + angular;
    const cosC = decay - amplitude * angular;
    return envelope * (sinC * Math.sin(angular * t) + cosC * Math.cos(angular * t)) * 1000; // per second
  };
  const settled = (t) => Math.abs(velocity(t)) <= 0.01 && Math.abs(1 - position(t)) <= 0.005;
  let duration = 0;
  while (!settled(duration) && duration < 20000) duration += 50;
  const points = Math.max(Math.round(duration / 30), 2);
  const samples = [];
  for (let i = 0; i < points; i++) {
    const t = (duration * i) / (points - 1);
    samples.push(settled(t) ? 1 : Math.round(position(t) * 10000) / 10000);
  }
  return { duration, easing: `linear(${samples.join(", ")})` };
}

// ---- writing -------------------------------------------------------------------------------

export function oklchCss({ components: [l, c, h], alpha }) {
  return alpha === undefined || alpha === 1 ? `oklch(${l} ${c} ${h})` : `oklch(${l} ${c} ${h} / ${Math.round(alpha * 100)}%)`;
}

export function renderCss(tokens) {
  const lines = [
    "/* Generated by `npm run tokens` from ../.factory/design/ (DESIGN.md and the DTCG sidecars",
    "   tokens/dark.tokens.json and tokens/motion.tokens.json), managed by ai-factory-core.",
    "   Do not edit: change the organisation tokens in core (ADR-0031, ADR-0032). */",
    "",
    "@theme inline {",
    ...Object.keys(tokens.light).map((n) => `  --color-${n}: var(--${n});`),
    `  --font-sans: ${cssFamilies([tokens.family, ...SANS_FALLBACK])};`,
    `  --font-heading: ${cssFamilies([tokens.family, ...SANS_FALLBACK])};`,
    `  --font-mono: ${cssFamilies(MONO)};`,
    "}",
    "",
    "@theme {",
    ...tokens.typography.flatMap((t) => [
      `  --text-${t.name}: ${t.size}px;`,
      `  --text-${t.name}--line-height: ${t.lineHeight}px;`,
    ]),
    ...tokens.rounded.map(([n, v]) => `  --radius-${n}: ${v}px;`),
    `  --spacing: ${tokens.unit}px;`,
    ...tokens.easings.map(([n, v]) => `  --ease-${n}: cubic-bezier(${v.join(", ")});`),
    ...tokens.springs.map(([n, s]) => `  --ease-spring-${n}: ${s.easing};`),
    "  --default-transition-duration: var(--motion-duration-instant);",
    "  --default-transition-timing-function: var(--ease-standard);",
    "}",
    "",
    ":root {",
    ...Object.entries(tokens.light).map(([n, v]) => `  --${n}: ${oklchCss(v)};`),
    `  --radius: ${tokens.rounded.find(([n]) => n === "lg")[1]}px;`,
    ...tokens.durations.map(([n, v]) => `  --motion-duration-${n}: ${v}ms;`),
    ...tokens.springs.map(([n, s]) => `  --motion-duration-spring-${n}: ${s.duration}ms;`),
    "}",
    "",
    ".dark {",
    ...Object.entries(tokens.dark).map(([n, v]) => `  --${n}: ${oklchCss(v)};`),
    "}",
    "",
    ...[...tokens.durations.map(([n]) => n), ...tokens.springs.map(([n]) => `spring-${n}`)].flatMap((n) => [
      `@utility duration-${n} {`,
      `  --tw-duration: var(--motion-duration-${n});`,
      `  transition-duration: var(--motion-duration-${n});`,
      "}",
      "",
    ]),
    "/* Enter and exit animations (tw-animate-css) default to the motion tokens. */",
    "@layer base {",
    "  [data-open],",
    "  [data-closed],",
    "  [data-starting-style],",
    "  [data-ending-style] {",
    "    --tw-duration: var(--motion-duration-fast);",
    "  }",
    "  [data-open],",
    "  [data-starting-style] {",
    "    --tw-ease: var(--ease-enter);",
    "  }",
    "  [data-closed],",
    "  [data-ending-style] {",
    "    --tw-ease: var(--ease-exit);",
    "  }",
    "}",
    "",
    "/* Reduced motion: nothing moves, scales or rotates; only opacity and colours change. */",
    "@media (prefers-reduced-motion: reduce) {",
    "  *,",
    "  ::before,",
    "  ::after {",
    "    --tw-enter-translate-x: 0 !important;",
    "    --tw-enter-translate-y: 0 !important;",
    "    --tw-enter-scale: 1 !important;",
    "    --tw-enter-rotate: 0 !important;",
    "    --tw-exit-translate-x: 0 !important;",
    "    --tw-exit-translate-y: 0 !important;",
    "    --tw-exit-scale: 1 !important;",
    "    --tw-exit-rotate: 0 !important;",
    "    transition-property: color, background-color, border-color, outline-color, text-decoration-color, fill, stroke,",
    "      opacity, box-shadow !important;",
    "  }",
    "}",
  ];
  return `${lines.join("\n")}\n`;
}

/** src/styles/motion.ts: the motion tokens as `motion` transition values (seconds). */
export function renderMotion(tokens) {
  const seconds = (ms) => Number((ms / 1000).toFixed(4));
  const lines = [
    "// Generated by `npm run tokens` from ../.factory/design/tokens/motion.tokens.json, managed by",
    "// ai-factory-core. Do not edit: change the organisation motion tokens in core (ADR-0032, ADR-0036).",
    "// Values for the `motion` library inside the catalogue: durations in seconds, cubic Bézier",
    "// curves and springs (visual duration in seconds, bounce).",
    "",
    "export const duration = {",
    ...tokens.durations.map(([n, v]) => `  ${n}: ${seconds(v)},`),
    "} as const;",
    "",
    "export const easing = {",
    ...tokens.easings.map(([n, v]) => `  ${n}: [${v.join(", ")}],`),
    "} as const;",
    "",
    "export const spring = {",
    ...tokens.springs.map(
      ([n, s]) => `  ${n}: { type: "spring", visualDuration: ${seconds(s.visualDuration)}, bounce: ${s.bounce} },`,
    ),
    "} as const;",
    "",
    "/** Leaving: fast, on the exit curve. */",
    "export const exit = { duration: duration.fast, ease: easing.exit } as const;",
    "",
  ];
  return lines.join("\n");
}

export function renderDtcg(tokens) {
  const colours = (set) =>
    Object.fromEntries(Object.entries(set).map(([n, v]) => [n, { $type: "color", $value: v }]));
  return {
    $description:
      "AI Factory organisation design tokens (DTCG 2025.10), generated from DESIGN.md and its sidecars. Colour names are shadcn/ui's semantic names.",
    light: { color: colours(tokens.light) },
    dark: { color: colours(tokens.dark) },
    font: {
      sans: { $type: "fontFamily", $value: [tokens.family, ...SANS_FALLBACK] },
      mono: { $type: "fontFamily", $value: MONO },
    },
    typography: Object.fromEntries(
      tokens.typography.map((t) => [
        t.name,
        {
          $type: "typography",
          $value: {
            fontFamily: "{font.sans}",
            fontSize: { value: t.size, unit: "px" },
            fontWeight: t.weight,
            lineHeight: Number((t.lineHeight / t.size).toFixed(4)),
            letterSpacing: { value: 0, unit: "px" },
          },
        },
      ]),
    ),
    radius: Object.fromEntries(tokens.rounded.map(([n, v]) => [n, { $type: "dimension", $value: { value: v, unit: "px" } }])),
    spacing: Object.fromEntries(
      tokens.spacing.map(([n, v]) => [n, { $type: "dimension", $value: { value: v, unit: "px" } }]),
    ),
    duration: Object.fromEntries(
      tokens.durations.map(([n, v]) => [n, { $type: "duration", $value: { value: v, unit: "ms" } }]),
    ),
    easing: Object.fromEntries(tokens.easings.map(([n, v]) => [n, { $type: "cubicBezier", $value: v }])),
    spring: Object.fromEntries(
      tokens.springs.map(([n, s]) => [
        n,
        {
          visualDuration: { $type: "duration", $value: { value: s.visualDuration, unit: "ms" } },
          bounce: { $type: "number", $value: s.bounce },
        },
      ]),
    ),
  };
}

// ---- contrast (WCAG 2.1) -------------------------------------------------------------------

/** Gamma-encoded sRGB channels (0..1) of an OKLCH colour, gamut-clipped. */
export function srgb(colour) {
  const [L, C, H] = colour.components;
  const a = C * Math.cos((H * Math.PI) / 180);
  const b = C * Math.sin((H * Math.PI) / 180);
  const l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3;
  const m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3;
  const s = (L - 0.0894841775 * a - 1.291485548 * b) ** 3;
  const clip = (x) => Math.min(1, Math.max(0, x));
  const r = clip(4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s);
  const g = clip(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s);
  const bl = clip(-0.0041960863 * l - 0.7034186147 * m + 1.707614701 * s);
  const encode = (x) => (x <= 0.0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - 0.055);
  return [r, g, bl].map(encode);
}

/** `colour` at `alpha` over an opaque `background`, as a browser composites it (sRGB). */
export function over(colour, alpha, background) {
  const [f, b] = [srgb(colour), srgb(background)];
  return { rgb: f.map((value, i) => alpha * value + (1 - alpha) * b[i]) };
}

/** Relative luminance of an OKLCH colour or of a composite from `over`. */
export function luminance(colour) {
  const decode = (x) => (x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4);
  const [r, g, b] = (colour.rgb ?? srgb(colour)).map(decode);
  return 0.2126 * r + 0.7152 * g + 0.0722 * b;
}

export function contrast(a, b) {
  const [x, y] = [luminance(a), luminance(b)].sort((p, q) => q - p);
  return (x + 0.05) / (y + 0.05);
}

// ---- command line --------------------------------------------------------------------------

function main(args) {
  const tokens = readDesign();
  const dtcg = args.indexOf("--dtcg");
  if (dtcg !== -1) {
    const file = args[dtcg + 1];
    if (!file) throw new Error("--dtcg needs a file name");
    writeFileSync(file, `${JSON.stringify(renderDtcg(tokens), null, 2)}\n`);
    console.log(`DTCG tokens written to ${file}`);
    return 0;
  }
  const outputs = [
    [TARGET, renderCss(tokens)],
    [MOTION_TARGET, renderMotion(tokens)],
  ];
  if (!args.includes("--check")) {
    for (const [target, expected] of outputs) writeFileSync(new URL(`../${target}`, import.meta.url), expected);
    console.log(`${outputs.map(([target]) => target).join(" and ")} generated from ${DESIGN}/`);
    return 0;
  }
  for (const [target, expected] of outputs) {
    let actual = "";
    try {
      actual = readFileSync(new URL(`../${target}`, import.meta.url), "utf8");
    } catch (error) {
      if (error?.code !== "ENOENT") throw error; // a missing file is reported as a mismatch below
    }
    if (actual !== expected) {
      console.error(`${target} does not match ${DESIGN}/. Run: npm run tokens`);
      return 1;
    }
  }
  let output;
  try {
    output = execFileSync("npx", ["--no-install", "designmd", "lint", `${DESIGN}/DESIGN.md`], { cwd: web, encoding: "utf8" });
  } catch (error) {
    output = error.stdout; // the linter exits non-zero on errors and still prints its report
    if (!output) throw error;
  }
  const report = JSON.parse(output);
  if (report.summary?.errors) {
    for (const finding of report.findings.filter((f) => f.severity === "error")) {
      console.error(`${DESIGN}/DESIGN.md: ${finding.path ?? ""} ${finding.message}`);
    }
    return 1;
  }
  console.log(`${TARGET} and ${MOTION_TARGET} match ${DESIGN}/; DESIGN.md lint: no errors`);
  return 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  try {
    process.exitCode = main(process.argv.slice(2));
  } catch (error) {
    console.error(`tokens: ${error instanceof Error ? error.message : error}`);
    process.exitCode = 1;
  }
}
