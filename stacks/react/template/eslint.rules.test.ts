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
    code: 'import { TaskList } from "@/features/tasks/TaskList";\nexport const x = TaskList;\n',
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
  { name: "the motion library", code: 'import { motion } from "motion/react";\nexport const x = motion;\n', rule: "no-restricted-imports" },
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
