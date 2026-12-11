// Proof that the lint rules of eslint.config.js fire (ai-factory-core ADR-0024).
// Each snippet is linted as if it lived at `file`; the listed rule must report it.
import { mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { ESLint } from "eslint";
import { afterAll, beforeAll, describe, expect, it } from "vitest";

// eslint.config.js gives every directory under src/features its own zone, so the
// cross-feature case needs a real second feature: a probe created for this test.
const probe = join(import.meta.dirname, "src/features/lint-probe");
let eslint: ESLint;

beforeAll(() => {
  mkdirSync(probe, { recursive: true });
  writeFileSync(join(probe, "Probe.tsx"), "export const Probe = 1;\n");
  eslint = new ESLint({ cwd: import.meta.dirname });
});
afterAll(() => rmSync(probe, { recursive: true, force: true }));

async function rulesFor(file: string, code: string): Promise<string[]> {
  const [result] = await eslint.lintText(code, { filePath: file });
  return (result?.messages ?? []).map((message) => message.ruleId ?? message.message);
}

const cases: Array<{ name: string; file: string; code: string; rule: string }> = [
  {
    name: "a feature imports another feature",
    file: "src/features/lint-probe/Report.tsx",
    code: 'import { TasksPage } from "@/features/tasks/TasksPage";\nexport const x = TasksPage;\n',
    rule: "import-x/no-restricted-paths",
  },
  {
    name: "the domain imports the API client",
    file: "src/domain/report.ts",
    code: 'import { listTasks } from "@/api/tasks";\nexport const x = listTasks;\n',
    rule: "import-x/no-restricted-paths",
  },
  {
    name: "shared components import a feature",
    file: "src/components/Widget.tsx",
    code: 'import { TasksPage } from "@/features/tasks/TasksPage";\nexport const x = TasksPage;\n',
    rule: "import-x/no-restricted-paths",
  },
  {
    name: "a feature imports the app shell",
    file: "src/features/tasks/Extra.tsx",
    code: 'import { App } from "@/app/App";\nexport const x = App;\n',
    rule: "import-x/no-restricted-paths",
  },
  {
    name: "an arbitrary Tailwind value",
    file: "src/features/tasks/Arbitrary.tsx",
    code: 'export const A = () => <p className="p-[13px]">x</p>;\n',
    rule: "better-tailwindcss/no-restricted-classes",
  },
  {
    name: "a colour class that is not a token",
    file: "src/features/tasks/Palette.tsx",
    code: 'export const A = () => <p className="text-red-500">x</p>;\n',
    rule: "better-tailwindcss/no-unknown-classes",
  },
  {
    name: "a colour literal",
    file: "src/features/tasks/Literal.ts",
    code: 'export const accent = "#ff0000";\n',
    rule: "no-restricted-syntax",
  },
  {
    name: "an inline style",
    file: "src/features/tasks/Inline.tsx",
    code: "export const A = () => <p style={{ margin: 0 }}>x</p>;\n",
    rule: "no-restricted-syntax",
  },
];

// Catalogue rules (ai-factory-core ADR-0031): each fires in product code and not inside the
// catalogue (src/components/ui), which is the one place allowed to use primitives and motion.
const catalogueCases: Array<{ name: string; code: string; rule: string }> = [
  {
    name: "a Base UI primitive",
    code: 'import { Dialog } from "@base-ui/react/dialog";\nexport const x = Dialog;\n',
    rule: "no-restricted-imports",
  },
  { name: "Radix", code: 'import { Dialog } from "radix-ui";\nexport const x = Dialog;\n', rule: "no-restricted-imports" },
  {
    name: "the motion library",
    code: 'import { AnimatePresence } from "motion/react";\nexport const x = AnimatePresence;\n',
    rule: "no-restricted-imports",
  },
  {
    name: "another icon set",
    code: 'import { FaBeer } from "react-icons/fa";\nexport const x = FaBeer;\n',
    rule: "no-restricted-imports",
  },
  {
    name: "another UI library",
    code: 'import { Button } from "@mui/material";\nexport const x = Button;\n',
    rule: "no-restricted-imports",
  },
  { name: "a raw <button>", code: "export const A = () => <button>Save</button>;\n", rule: "no-restricted-syntax" },
  { name: "a raw <input>", code: "export const A = () => <input aria-label=\"q\" />;\n", rule: "no-restricted-syntax" },
  { name: "a raw <select>", code: "export const A = () => <select aria-label=\"q\" />;\n", rule: "no-restricted-syntax" },
  { name: "a raw <textarea>", code: "export const A = () => <textarea aria-label=\"q\" />;\n", rule: "no-restricted-syntax" },
  { name: "a raw <dialog>", code: "export const A = () => <dialog open>x</dialog>;\n", rule: "no-restricted-syntax" },
  { name: "a <style> element", code: "export const A = () => <style>{`p{}`}</style>;\n", rule: "no-restricted-syntax" },
  {
    name: "a stylesheet link",
    code: 'export const A = () => <link rel="stylesheet" href="/x.css" />;\n',
    rule: "no-restricted-syntax",
  },
  {
    name: "a stylesheet link in an expression",
    code: 'export const A = () => <link rel={"alternate stylesheet"} href="/x.css" />;\n',
    rule: "no-restricted-syntax",
  },
  {
    name: "a stylesheet link in a template literal",
    code: "export const A = () => <link rel={`stylesheet`} href=\"/x.css\" />;\n",
    rule: "no-restricted-syntax",
  },
  { name: "a stylesheet import", code: 'import "some-kit/dist/style.css";\n', rule: "no-restricted-imports" },
  {
    name: "black or white instead of a token",
    code: 'export const A = () => <p className="bg-black/30 text-white">x</p>;\n',
    rule: "better-tailwindcss/no-restricted-classes",
  },
];

describe("catalogue rules of the stack", () => {
  it.each(catalogueCases)("$name fires in a feature → $rule", async ({ code, rule }) => {
    expect(await rulesFor("src/features/tasks/Probe.tsx", code)).toContain(rule);
  });

  it.each(catalogueCases)("$name is allowed inside the catalogue", async ({ code, rule }) => {
    expect(await rulesFor("src/components/ui/probe.tsx", code)).not.toContain(rule);
  });

  it("names the catalogue component to use", async () => {
    const [result] = await eslint.lintText("export const A = () => <button>Save</button>;\n", {
      filePath: "src/features/tasks/Probe.tsx",
    });
    expect(result?.messages.map((m) => m.message)).toContain(
      "Use Button from @/components/ui/button instead of a raw <button> (ai-factory-core UI catalogue).",
    );
  });

  it("applies to JavaScript files too", async () => {
    expect(
      await rulesFor("src/features/tasks/Probe.jsx", 'import { Dialog } from "@base-ui/react/dialog";\nexport const x = Dialog;\n'),
    ).toContain("no-restricted-imports");
  });

  it("allows a link that is not a stylesheet", async () => {
    const code = 'export const A = () => <link rel="icon" href="/favicon.svg" />;\n';
    expect(await rulesFor("src/features/tasks/Probe.tsx", code)).not.toContain("no-restricted-syntax");
  });

  it("does not take font-black for a colour", async () => {
    expect(
      await rulesFor("src/features/tasks/Probe.tsx", 'export const A = () => <p className="font-black">x</p>;\n'),
    ).not.toContain("better-tailwindcss/no-restricted-classes");
  });

  it("keeps the token rules inside the catalogue", async () => {
    expect(await rulesFor("src/components/ui/probe.tsx", 'export const accent = "#ff0000";\n')).toContain(
      "no-restricted-syntax",
    );
  });
});

// Catalogue v1 (ai-factory-core ADR-0035, ADR-0036): libraries behind the blocks, the router
// only in src/app/routes.tsx, the full motion component nowhere, shadows only in the catalogue.
const FEATURE = "src/features/tasks/Probe.tsx";
const BLOCK = "src/components/blocks/probe.tsx";
const UI = "src/components/ui/probe.tsx";
const ROUTES = "src/app/routes.tsx";
const table = 'import { useTable } from "@tanstack/react-table";\nexport const x = useTable;\n';
const tableCore = 'import { tableFeatures } from "@tanstack/table-core";\nexport const x = tableFeatures;\n';
const form = 'import { useForm } from "react-hook-form";\nexport const x = useForm;\n';
const resolver = 'import { zodResolver } from "@hookform/resolvers/zod";\nexport const x = zodResolver;\n';
const router = 'import { createRouter } from "@tanstack/react-router";\nexport const x = createRouter;\n';
const motionComponent = 'import { motion } from "motion/react";\nexport const x = motion;\n';
const motionClient = 'import * as motion from "motion/react-client";\nexport const x = motion;\n';
const lazyMotion = 'import { AnimatePresence } from "motion/react";\nimport * as m from "motion/react-m";\nexport const x = [AnimatePresence, m];\n';
const shadow = 'export const A = () => <p className="rounded-lg shadow-lg">x</p>;\n';

describe("catalogue v1 rules", () => {
  it.each([
    ["the table library", table],
    ["the table core", tableCore],
    ["the form library", form],
    ["the form resolver", resolver],
    ["the router", router],
  ])("%s fires in a feature", async (_name, code) => {
    expect(await rulesFor(FEATURE, code)).toContain("no-restricted-imports");
  });

  it.each([
    ["the table library", table],
    ["the form library", form],
    ["the form resolver", resolver],
    ["the router", router],
    ["the lazy motion components", lazyMotion],
  ])("%s is allowed in a block", async (_name, code) => {
    expect(await rulesFor(BLOCK, code)).not.toContain("no-restricted-imports");
  });

  it("allows the router in src/app/routes.tsx only", async () => {
    expect(await rulesFor(ROUTES, router)).not.toContain("no-restricted-imports");
    expect(await rulesFor("src/app/App.tsx", router)).toContain("no-restricted-imports");
    expect(await rulesFor(ROUTES, table)).toContain("no-restricted-imports");
  });

  it("names the navigation adapters when a feature imports the router", async () => {
    const [result] = await eslint.lintText(router, { filePath: FEATURE });
    expect(result?.messages.map((m) => m.message).join("\n")).toContain("@/components/blocks/navigation");
  });

  it.each([
    ["a block", BLOCK],
    ["a catalogue component", UI],
    ["a feature", FEATURE],
  ])("bans the full motion component in %s", async (_name, file) => {
    expect(await rulesFor(file, motionComponent)).toContain("no-restricted-imports");
    expect(await rulesFor(file, motionClient)).toContain("no-restricted-imports");
  });

  it("allows the lazy motion components inside the catalogue only", async () => {
    expect(await rulesFor(UI, lazyMotion)).not.toContain("no-restricted-imports");
    expect(await rulesFor(FEATURE, lazyMotion)).toContain("no-restricted-imports");
  });

  it("blocks compose catalogue components instead of primitives and raw elements", async () => {
    expect(await rulesFor(BLOCK, 'import { Dialog } from "@base-ui/react/dialog";\nexport const x = Dialog;\n')).toContain(
      "no-restricted-imports",
    );
    expect(await rulesFor(BLOCK, "export const A = () => <button>Save</button>;\n")).toContain("no-restricted-syntax");
    expect(await rulesFor(BLOCK, 'export const A = () => <p className="p-[13px]">x</p>;\n')).toContain(
      "better-tailwindcss/no-restricted-classes",
    );
  });

  it("allows shadows only in the catalogue (aesthetic rule E6)", async () => {
    expect(await rulesFor(FEATURE, shadow)).toContain("better-tailwindcss/no-restricted-classes");
    expect(await rulesFor(FEATURE, 'export const A = () => <p className="hover:drop-shadow-sm">x</p>;\n')).toContain(
      "better-tailwindcss/no-restricted-classes",
    );
    expect(await rulesFor(BLOCK, shadow)).not.toContain("better-tailwindcss/no-restricted-classes");
    expect(await rulesFor(UI, shadow)).not.toContain("better-tailwindcss/no-restricted-classes");
  });
});

// Seeded violations of the aesthetic rules E7 and E10 (spec 063 US5/2).
describe("names and labels that lint enforces", () => {
  it("rejects an icon-only button without an accessible name (E7)", async () => {
    const code = 'import { Button } from "@/components/ui/button";\nexport const A = () => <Button size="icon-sm">x</Button>;\n';
    expect(await rulesFor(FEATURE, code)).toContain("no-restricted-syntax");
  });

  it("accepts an icon-only button with an accessible name", async () => {
    const code = 'import { Button } from "@/components/ui/button";\nexport const A = () => <Button size="icon-sm" aria-label="Close">x</Button>;\n';
    expect(await rulesFor(FEATURE, code)).not.toContain("no-restricted-syntax");
  });

  it("rejects a status shown by colour alone (E10)", async () => {
    const code = 'export const A = () => <span className="size-2 rounded-full bg-success" />;\n';
    expect(await rulesFor(FEATURE, code)).toContain("better-tailwindcss/no-restricted-classes");
    expect(await rulesFor(BLOCK, code)).not.toContain("better-tailwindcss/no-restricted-classes");
  });

  it("rejects the primary colour on text (E10)", async () => {
    for (const className of ["text-primary", "hover:text-primary", "decoration-primary"]) {
      const code = `export const A = () => <a href="/x" className="${className}">Link</a>;\n`;
      expect(await rulesFor(FEATURE, code)).toContain("better-tailwindcss/no-restricted-classes");
      expect(await rulesFor(BLOCK, code)).toContain("better-tailwindcss/no-restricted-classes");
    }
    expect(await rulesFor(FEATURE, 'export const A = () => <span className="bg-primary text-primary-foreground">1</span>;\n')).toEqual([]);
  });

  it("accepts a status colour on text", async () => {
    expect(await rulesFor(FEATURE, 'export const A = () => <p className="text-destructive">Over limit</p>;\n')).toEqual([]);
  });
});

describe("lint cannot be switched off from product code", () => {
  // The lint script of package.json, which product CI keeps exact (check_catalogue_changes.py).
  const lint: string = JSON.parse(readFileSync(join(import.meta.dirname, "package.json"), "utf8")).scripts.lint;
  const nested = join(import.meta.dirname, "src/features/lint-nested");
  const strict = () => new ESLint({ cwd: import.meta.dirname, allowInlineConfig: false, overrideConfigFile: "eslint.config.js" });
  const primitive = 'import { Dialog } from "@base-ui/react/dialog";\nexport const x = Dialog;\n';

  beforeAll(() => {
    mkdirSync(nested, { recursive: true });
    writeFileSync(join(nested, "eslint.config.js"), "export default [{}];\n");
  });
  afterAll(() => rmSync(nested, { recursive: true, force: true }));

  async function strictRules(file: string, code: string): Promise<string[]> {
    const [result] = await strict().lintText(code, { filePath: file });
    return (result?.messages ?? []).map((message) => message.ruleId ?? message.message);
  }

  it("runs ESLint without inline configuration and with the root configuration only", () => {
    expect(lint.split(" && ")[0]).toBe("eslint . --max-warnings=0 --no-inline-config -c eslint.config.js");
  });

  it.each([
    "// eslint-disable-next-line no-restricted-imports\n",
    "/* eslint-disable */\n",
    '/* eslint no-restricted-imports: "off" */\n',
  ])("ignores %s", async (comment) => {
    expect(await rulesFor("src/features/tasks/Probe.tsx", comment + primitive)).not.toContain("no-restricted-imports");
    expect(await strictRules("src/features/tasks/Probe.tsx", comment + primitive)).toContain("no-restricted-imports");
  });

  it("ignores a nested ESLint configuration", async () => {
    expect(await rulesFor("src/features/lint-nested/Probe.tsx", primitive)).not.toContain("no-restricted-imports");
    expect(await strictRules("src/features/lint-nested/Probe.tsx", primitive)).toContain("no-restricted-imports");
  });
});

describe("lint rules of the stack", () => {
  it.each(cases)("$name → $rule", async ({ file, code, rule }) => {
    expect(await rulesFor(file, code)).toContain(rule);
  });

  it("accepts code that follows the rules", async () => {
    const code =
      'import { TaskSchema } from "@/domain/task";\nexport const A = () => <p className="p-4 text-muted-foreground">{TaskSchema.description}</p>;\n';
    expect(await rulesFor("src/features/tasks/Ok.tsx", code)).toEqual([]);
  });
});

// "AI slop" (spec 061 FR-009, US5, SC-005): each look fails in a feature and is silent in the
// catalogue and the blocks; transition-all fails everywhere.
const slop: Array<[string, string]> = [
  ["gradient text", '<h1 className="bg-linear-to-r from-primary to-accent bg-clip-text text-transparent">x</h1>'],
  ["a radial halo", '<div className="bg-radial from-primary/20">x</div>'],
  ["a bounce animation", '<span className="animate-bounce">x</span>'],
  ["a pulsing dot", '<span className="size-2 animate-pulse rounded-full bg-primary" />'],
  ["a side stripe", '<div className="rounded-lg border-l-4 border-primary">x</div>'],
  ["a logical side stripe", '<div className="border-s-2 border-primary">x</div>'],
  ["tight letter spacing", '<h1 className="tracking-tighter">x</h1>'],
  ["wide letter spacing", '<p className="text-xs tracking-widest uppercase">x</p>'],
  ["a line height override", '<h1 className="leading-none">x</h1>'],
  ["justified text", '<p className="text-justify">x</p>'],
  ["a clip-path shape", '<div className="clip-circle">x</div>'],
];

describe("anti-slop rules (spec 061 FR-009)", () => {
  it.each(slop)("%s fails in a feature", async (_name, jsx) => {
    expect(await rulesFor(FEATURE, `export const A = () => ${jsx};\n`)).toContain("better-tailwindcss/no-restricted-classes");
  });

  it.each(slop)("%s is silent in a block and in the catalogue", async (_name, jsx) => {
    expect(await rulesFor(BLOCK, `export const A = () => ${jsx};\n`)).not.toContain("better-tailwindcss/no-restricted-classes");
    expect(await rulesFor(UI, `export const A = () => ${jsx};\n`)).not.toContain("better-tailwindcss/no-restricted-classes");
  });

  it.each([
    ["a feature", FEATURE],
    ["a block", BLOCK],
    ["a catalogue component", UI],
  ])("transition-all fails in %s", async (_name, file) => {
    expect(await rulesFor(file, 'export const A = () => <p className="transition-all">x</p>;\n')).toContain(
      "better-tailwindcss/no-restricted-classes",
    );
  });

  it("names the alternative", async () => {
    const [result] = await eslint.lintText('export const A = () => <p className="animate-bounce">x</p>;\n', { filePath: FEATURE });
    expect(result?.messages.map((m) => m.message).join("\n")).toContain("Spinner or Skeleton");
  });

  it("allows a 1 px side border, transition and the type scale", async () => {
    const code = 'export const A = () => <p className="border-b text-sm transition hover:text-foreground">x</p>;\n';
    expect(await rulesFor(FEATURE, code)).toEqual([]);
  });

  const nested =
    'import { Card, CardContent } from "@/components/ui/card";\nexport const A = () => <Card><CardContent><Card>x</Card></CardContent></Card>;\n';
  it("rejects a Card inside a Card in a feature", async () => {
    expect(await rulesFor(FEATURE, nested)).toContain("no-restricted-syntax");
    expect(await rulesFor(BLOCK, nested)).not.toContain("no-restricted-syntax");
  });

  it("accepts sibling cards", async () => {
    const code = 'import { Card } from "@/components/ui/card";\nexport const A = () => <div><Card>a</Card><Card>b</Card></div>;\n';
    expect(await rulesFor(FEATURE, code)).not.toContain("no-restricted-syntax");
  });
});

// End-to-end gates (spec 061 FR-008, US4, SC-004): tests use ./state and cannot skip, focus,
// expect a failure, scan or take screenshots their own way.
const SPEC = "e2e/probe.spec.ts";
const header = 'import { checkState, expect, test } from "./state";\n';
const testOnly = 'import { test } from "./state";\n';
const e2eViolations: Array<[string, string, string]> = [
  ["Playwright's own test", 'import { test } from "@playwright/test";\ntest("x", async () => {});\n', "@typescript-eslint/no-restricted-imports"],
  ["an own axe scan", 'import AxeBuilder from "@axe-core/playwright";\nexport const x = AxeBuilder;\n', "@typescript-eslint/no-restricted-imports"],
  ["test.skip", `${header}test.skip("x", async () => {});\n`, "no-restricted-syntax"],
  ["test.only", `${header}test.only("x", async () => {});\n`, "no-restricted-syntax"],
  ["test.fail", `${header}test.fail("x", async () => {});\n`, "no-restricted-syntax"],
  ["test.describe.skip", `${header}test.describe.skip("x", () => {});\n`, "no-restricted-syntax"],
  ["testInfo.skip", `${header}test("x", async ({ page }, testInfo) => { testInfo.skip(); await page.goto("/"); });\n`, "no-restricted-syntax"],
  ["test.info().fail", `${header}test("x", async () => { test.info().fail(); });\n`, "no-restricted-syntax"],
  ["a destructured skip", `${header}const { skip } = test;\nskip();\n`, "no-restricted-syntax"],
  ["a skip inside a test", `${header}test("x", async () => { test.skip(); });\n`, "no-restricted-syntax"],
  ["an own screenshot comparison", `${header}test("x", async ({ page }) => { await expect(page).toHaveScreenshot(); });\n`, "no-restricted-syntax"],
  ["an own screenshot", `${header}test("x", async ({ page }) => { await page.screenshot({ path: "a.png" }); });\n`, "no-restricted-syntax"],
  ["a new AxeBuilder", `${header}declare const AxeBuilder: any;\nexport const x = new AxeBuilder({});\n`, "no-restricted-syntax"],
  ["a disabled axe rule", `${header}declare const scan: any;\nscan.disableRules(["color-contrast"]);\n`, "no-restricted-syntax"],
  ["an excluded element", `${header}declare const scan: any;\nscan.exclude(".chart");\n`, "no-restricted-syntax"],
  ["test.fixme without a core issue", `${header}test.fixme("x", async () => {});\n`, "ai-factory/fixme-needs-core-issue"],
  [
    "test.fixme linking another repository",
    `${header}// https://github.com/acme/product/issues/3\ntest.fixme("x", async () => {});\n`,
    "ai-factory/fixme-needs-core-issue",
  ],
];

describe("end-to-end gates (spec 061 FR-008)", () => {
  it.each(e2eViolations)("%s fails", async (_name, code, rule) => {
    expect(await rulesFor(SPEC, code)).toContain(rule);
  });

  it("accepts a test that ends with checkState", async () => {
    const code = `${header}test("x", async ({ page }) => {\n  await page.goto("/");\n  await expect(page).toHaveTitle("x");\n  await checkState(page, "home");\n});\n`;
    expect(await rulesFor(SPEC, code)).toEqual([]);
  });

  it("lets a test or a helper move its page clock (ai-factory-core #146)", async () => {
    const spec = `${header}test("x", async ({ page }) => {\n  await page.clock.setFixedTime("2027-01-01T09:00:00Z");\n  await page.clock.fastForward("01:00");\n  await page.goto("/");\n  await expect(page).toHaveTitle("x");\n  await checkState(page, "later");\n});\n`;
    expect(await rulesFor(SPEC, spec)).toEqual([]);
    const helper = 'import type { Page } from "@playwright/test";\nexport const later = (page: Page) => page.clock.setFixedTime("2027-01-01T09:00:00Z");\n';
    expect(await rulesFor("e2e/helpers.ts", helper)).toEqual([]);
  });

  it("accepts type imports from Playwright in helpers", async () => {
    const code = 'import type { Page } from "@playwright/test";\nexport const open = (page: Page) => page.goto("/");\n';
    expect(await rulesFor("e2e/helpers.ts", code)).toEqual([]);
  });

  it.each([
    ["in a comment above it", `${testOnly}// Catalogue defect: https://github.com/AdamixD/ai-factory-core/issues/61\ntest.fixme("x", async () => {});\n`],
    ["in its title", `${testOnly}test.fixme("waits for https://github.com/AdamixD/ai-factory-core/issues/61", async () => {});\n`],
  ])("accepts test.fixme with a core issue link %s", async (_name, code) => {
    expect(await rulesFor(SPEC, code)).toEqual([]);
  });

  it("leaves the state helper itself alone", async () => {
    const code = 'import AxeBuilder from "@axe-core/playwright";\nimport { test } from "@playwright/test";\nexport const x = [AxeBuilder, test];\n';
    expect(await rulesFor("e2e/state.ts", code)).toEqual([]);
  });
});

// Guardrails of ai-factory-core's errors policy (constitution VI, ADR-0058): each test is named with
// the rule ID, checks the effective configuration of every kind of linted file and the behaviour.
describe("guardrails of the errors policy", () => {
  const linted = ["src/features/tasks/Load.ts", "src/components/ui/Probe.tsx", "e2e/probe.spec.ts", "scripts/probe.mjs"];

  async function effective(rule: string): Promise<unknown[]> {
    const severities: unknown[] = [];
    for (const file of linted) {
      const config = (await eslint.calculateConfigForFile(file)) as { rules?: Record<string, unknown[]> };
      severities.push(config.rules?.[rule]);
    }
    return severities;
  }

  it("GR-ERR-001: an empty catch block is an error in every linted file", async () => {
    for (const setting of await effective("no-empty")) {
      expect(setting).toEqual([2, expect.objectContaining({ allowEmptyCatch: false })]);
    }
    const swallowed = "export function load(read: () => void) {\n  try {\n    read();\n  } catch {}\n}\n";
    expect(await rulesFor("src/features/tasks/Load.ts", swallowed)).toContain("no-empty");
    const handled = "export function load(read: () => void) {\n  try {\n    read();\n  } catch (error) {\n    throw new Error(\"load failed\", { cause: error });\n  }\n}\n";
    expect(await rulesFor("src/features/tasks/Load.ts", handled)).not.toContain("no-empty");
  });

  it("GR-ERR-002: an error thrown while handling another keeps it as the cause", async () => {
    for (const setting of await effective("preserve-caught-error")) {
      expect(setting).toEqual([2, expect.objectContaining({ requireCatchParameter: true })]);
    }
    const lost = "export function load(read: () => void) {\n  try {\n    read();\n  } catch (error) {\n    throw new Error(\"load failed\");\n  }\n}\n";
    expect(await rulesFor("src/features/tasks/Load.ts", lost)).toContain("preserve-caught-error");
    const unnamed = "export function load(read: () => void) {\n  try {\n    read();\n  } catch {\n    throw new Error(\"load failed\");\n  }\n}\n";
    expect(await rulesFor("src/features/tasks/Load.ts", unnamed)).toContain("preserve-caught-error");
    const kept = "export function load(read: () => void) {\n  try {\n    read();\n  } catch (error) {\n    throw new Error(\"load failed\", { cause: error });\n  }\n}\n";
    expect(await rulesFor("src/features/tasks/Load.ts", kept)).not.toContain("preserve-caught-error");
  });
});
