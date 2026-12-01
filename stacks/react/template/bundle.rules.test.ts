// Proof that the motion budget check fails on an oversized motion chunk, a missing chunk and a
// bundled full motion component (ai-factory-core ADR-0036, spec 063 SC-006).
// @vitest-environment node
import { randomBytes } from "node:crypto";
import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, beforeEach, describe, expect, it } from "vitest";
import { BUDGET, checkBundle } from "./scripts/check-bundle.mjs";

let dist: string;

function build(chunks: Record<string, { content: string | Buffer; modules: string[] }>) {
  mkdirSync(join(dist, "assets"), { recursive: true });
  mkdirSync(join(dist, ".vite"), { recursive: true });
  for (const [name, { content }] of Object.entries(chunks)) writeFileSync(join(dist, "assets", name), content);
  const modules = Object.fromEntries(Object.entries(chunks).map(([name, { modules }]) => [`assets/${name}`, modules]));
  writeFileSync(join(dist, ".vite/modules.json"), JSON.stringify(modules));
}

const lazy = ["framer-motion/dist/es/render/components/m/create.mjs", "motion-dom/dist/es/animation/generators/spring.mjs"];

beforeEach(() => {
  dist = mkdtempSync(join(tmpdir(), "bundle-"));
});
afterEach(() => rmSync(dist, { recursive: true, force: true }));

describe("motion budget", () => {
  it("passes a small motion chunk built from the lazy components", () => {
    build({
      "motion-abc.js": { content: "export const m = 1;\n", modules: lazy },
      "index-abc.js": { content: "x", modules: ["src/main.tsx"] },
    });
    expect(checkBundle(dist)).toEqual([]);
  });

  it("fails when the motion chunk exceeds the budget", () => {
    build({ "motion-abc.js": { content: randomBytes(BUDGET + 5_000), modules: lazy } });
    expect(checkBundle(dist)).toEqual([expect.stringMatching(/motion-abc\.js: .* exceeds the motion budget of 55 kB/)]);
  });

  it("fails when the full motion component is bundled", () => {
    build({
      "motion-abc.js": { content: "x", modules: [...lazy, "framer-motion/dist/es/render/components/motion/proxy.mjs"] },
    });
    expect(checkBundle(dist)).toEqual([expect.stringMatching(/bundles the full motion component/)]);
  });

  it("fails without a motion chunk (vite.config.ts no longer names it)", () => {
    build({ "index-abc.js": { content: "x", modules: lazy } });
    expect(checkBundle(dist)).toEqual([expect.stringMatching(/expected one motion chunk/)]);
  });

  it("fails without the module list", () => {
    mkdirSync(join(dist, "assets"), { recursive: true });
    expect(checkBundle(dist)).toEqual([expect.stringMatching(/no build output with \.vite\/modules\.json/)]);
  });
});
