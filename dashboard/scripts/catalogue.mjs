// The UI catalogue of core for the dashboard (ADR-0062: core applies its own design system to
// itself). Copies every file of stacks/react/catalogue/registry.json to the place a product gets
// it from `factory init` (src/components/ui/, src/components/blocks/, src/styles/), so the
// dashboard always builds on the catalogue of the same commit. The copies are not committed
// (.gitignore; the copied globals.css gains an `@source` of the catalogue itself, since Tailwind
// skips ignored files); the blocks' own tests stay in the catalogue, where the template smoke runs them.
//
//   npm run catalogue            copy (run by predev, prebuild, pretest, pretypecheck, prelint, pree2e)
import { appendFileSync, copyFileSync, mkdirSync, readFileSync, rmSync } from "node:fs";
import { basename, dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const DASHBOARD = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const CATALOGUE = resolve(DASHBOARD, "../stacks/react/catalogue");
const OWNED = ["src/components/ui", "src/components/blocks", "src/styles"];

const registry = JSON.parse(readFileSync(join(CATALOGUE, "registry.json"), "utf8"));
for (const directory of OWNED) rmSync(join(DASHBOARD, directory), { recursive: true, force: true });
let copied = 0;
for (const item of registry.items) {
  for (const file of item.files) {
    if (/\.test\.tsx?$/.test(file.path)) continue;
    const target = file.target ?? `src/components/ui/${basename(file.path)}`;
    if (!OWNED.some((directory) => target.startsWith(`${directory}/`))) {
      throw new Error(`catalogue: ${file.path} targets ${target}, outside ${OWNED.join(", ")}`);
    }
    mkdirSync(dirname(join(DASHBOARD, target)), { recursive: true });
    copyFileSync(join(CATALOGUE, file.path), join(DASHBOARD, target));
    copied += 1;
  }
}
// Tailwind skips git-ignored files when it looks for classes, even under an explicit @source;
// the copies have the same classes as the catalogue itself, so it reads those.
appendFileSync(
  join(DASHBOARD, "src/styles/globals.css"),
  '\n/* Added by dashboard/scripts/catalogue.mjs: the copies are git-ignored, so Tailwind reads the catalogue. */\n@source "../../../stacks/react/catalogue";\n',
);
console.log(`catalogue: ${copied} files from stacks/react/catalogue`);
