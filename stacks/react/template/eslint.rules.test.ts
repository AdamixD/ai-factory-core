// Proof that the lint rules of eslint.config.js fire (ai-factory-core ADR-0024).
// Each snippet is linted as if it lived at `file`; the listed rule must report it.
import { mkdirSync, rmSync, writeFileSync } from "node:fs";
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

describe("lint rules of the stack", () => {
  it.each(cases)("$name → $rule", async ({ file, code, rule }) => {
    expect(await rulesFor(file, code)).toContain(rule);
  });

  it("accepts code that follows the rules", async () => {
    const code =
      'import { TaskSchema } from "@/domain/task";\nexport const A = () => <p className="p-md text-muted-foreground">{TaskSchema.description}</p>;\n';
    expect(await rulesFor("src/features/tasks/Ok.tsx", code)).toEqual([]);
  });
});
