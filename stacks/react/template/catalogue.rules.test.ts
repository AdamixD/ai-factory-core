// Proof that the catalogue lock check fails on every change to the catalogue
// (ai-factory-core ADR-0031, FR-20): edit, removal, addition, a lock entry outside it.
// @vitest-environment node
import { createHash } from "node:crypto";
import { mkdirSync, mkdtempSync, rmSync, unlinkSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { checkCatalogue, LOCK } from "./scripts/check-catalogue.mjs";

const files: Record<string, string> = {
  "web/src/components/ui/button.tsx": "export const Button = 1;\n",
  "web/src/components/ui/README.md": "# UI catalogue\n",
  "web/src/components/blocks/data-table/toolbar.tsx": "export const Toolbar = 1;\n",
  "web/src/styles/globals.css": '@import "tailwindcss";\n',
};
let root: string;

function write(rel: string, content: string) {
  mkdirSync(dirname(join(root, rel)), { recursive: true });
  writeFileSync(join(root, rel), content);
}

function writeLock(entries: Record<string, string>) {
  const hashes = Object.fromEntries(
    Object.entries(entries).map(([rel, content]) => [rel, createHash("sha256").update(content).digest("hex")]),
  );
  write(LOCK, JSON.stringify({ schema: 1, "core-commit": "abc", files: hashes }));
}

beforeEach(() => {
  root = mkdtempSync(join(tmpdir(), "catalogue-"));
  for (const [rel, content] of Object.entries(files)) write(rel, content);
  writeLock(files);
  write("web/src/features/tasks/TasksPage.tsx", "export const x = 1;\n"); // outside the catalogue
});
afterEach(() => rmSync(root, { recursive: true, force: true }));

describe("catalogue lock check", () => {
  it("passes when the catalogue equals the lock", () => {
    expect(checkCatalogue(root)).toEqual([]);
  });

  it("fails on an edited component and names it", () => {
    write("web/src/components/ui/button.tsx", "export const Button = 2;\n");
    expect(checkCatalogue(root)).toEqual([expect.stringMatching(/^web\/src\/components\/ui\/button\.tsx: changed/)]);
  });

  it("fails on an edited block and names it", () => {
    write("web/src/components/blocks/data-table/toolbar.tsx", "export const Toolbar = 2;\n");
    expect(checkCatalogue(root)).toEqual([expect.stringMatching(/^web\/src\/components\/blocks\/data-table\/toolbar\.tsx: changed/)]);
  });

  it("fails on a block added or removed in the product", () => {
    write("web/src/components/blocks/my-block.tsx", "export const MyBlock = 1;\n");
    unlinkSync(join(root, "web/src/components/blocks/data-table/toolbar.tsx"));
    const problems = checkCatalogue(root).join("\n");
    expect(problems).toMatch(/my-block\.tsx: not part of the catalogue/);
    expect(problems).toMatch(/toolbar\.tsx: missing/);
  });

  it("fails on an edited stylesheet (product tokens)", () => {
    write("web/src/styles/globals.css", '@import "tailwindcss";\n@theme { --color-brand: red; }\n');
    expect(checkCatalogue(root)).toEqual([expect.stringMatching(/^web\/src\/styles\/globals\.css: changed/)]);
  });

  it("fails on a removed file", () => {
    unlinkSync(join(root, "web/src/components/ui/button.tsx"));
    expect(checkCatalogue(root)).toEqual([expect.stringMatching(/button\.tsx: missing/)]);
  });

  it("fails on a file added to the catalogue directories", () => {
    write("web/src/components/ui/date-picker.tsx", "export const DatePicker = 1;\n");
    write("web/src/styles/brand.css", ":root {}\n");
    const problems = checkCatalogue(root);
    expect(problems).toHaveLength(2);
    expect(problems.join("\n")).toMatch(/date-picker\.tsx: not part of the catalogue/);
    expect(problems.join("\n")).toMatch(/brand\.css: not part of the catalogue/);
  });

  it("fails on a lock entry outside the catalogue directories", () => {
    writeLock({ ...files, "web/src/features/tasks/TasksPage.tsx": "export const x = 1;\n" });
    expect(checkCatalogue(root)).toEqual([expect.stringMatching(/TasksPage\.tsx is outside/)]);
  });

  it("fails without a lock", () => {
    unlinkSync(join(root, LOCK));
    expect(checkCatalogue(root)).toEqual([expect.stringMatching(/ui\.lock\.json: missing/)]);
  });

  it("fails on a stylesheet outside the catalogue", () => {
    write("web/src/features/tasks/brand.css", ":root { --primary: red; }\n");
    expect(checkCatalogue(root)).toEqual([expect.stringMatching(/brand\.css: a stylesheet outside web\/src\/styles/)]);
  });

  it("fails on a stylesheet anywhere else under web/", () => {
    write("web/brand.css", ":root { --primary: red; }\n");
    write("web/node_modules/kit/style.css", "p {}\n"); // installed packages are not scanned
    expect(checkCatalogue(root)).toEqual([expect.stringMatching(/^web\/brand\.css: a stylesheet outside/)]);
  });

  it("fails on styles in index.html", () => {
    write("web/index.html", "<html><head><style>:root{--primary:red}</style></head></html>\n");
    expect(checkCatalogue(root)).toEqual([expect.stringMatching(/index\.html: a <style> element/)]);
    for (const link of [
      '<link rel="stylesheet" href="/brand.css">',
      '<link rel = "stylesheet" href="/brand.css">',
      '<link href="/brand.css" rel="alternate stylesheet">',
      "<link rel=stylesheet href=/brand.css>",
    ]) {
      write("web/index.html", `<html><head>${link}</head></html>\n`);
      expect(checkCatalogue(root), link).toHaveLength(1);
    }
  });

  it("accepts the template's index.html", () => {
    write("web/index.html", '<html><head><title>Product</title></head><body><script type="module" src="/src/main.tsx"></script></body></html>\n');
    expect(checkCatalogue(root)).toEqual([]);
  });

  it("tells the developer that core owns the catalogue", () => {
    write("web/src/components/ui/button.tsx", "changed\n");
    expect(checkCatalogue(root)[0]).toContain("owned by ai-factory-core");
  });
});
