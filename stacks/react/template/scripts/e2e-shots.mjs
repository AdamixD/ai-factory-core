// Screenshots for the `ui` review (ai-factory-core spec 061 FR-003, ADR-0037): runs the
// end-to-end tests here (no container, no comparison) and saves a full-page screenshot of every
// state that e2e/state.ts checks, in light and dark mode, as <dir>/<project>/<spec>/<state>.png.
// This file is protected: a product never edits it.
//
//   npm run e2e:shots -- <dir> [<playwright arguments>]
import { spawnSync } from "node:child_process";
import { existsSync, readdirSync, rmSync, statSync } from "node:fs";
import { join, resolve } from "node:path";

function count(root) {
  if (!existsSync(root)) return 0;
  return readdirSync(root).reduce((total, name) => {
    const full = join(root, name);
    return total + (statSync(full).isDirectory() ? count(full) : name.endsWith(".png") ? 1 : 0);
  }, 0);
}

const [target, ...args] = process.argv.slice(2);
if (!target) {
  console.error("e2e-shots: usage: npm run e2e:shots -- <dir> [<playwright arguments>]");
  process.exit(1);
}
const directory = resolve(target);
rmSync(directory, { recursive: true, force: true });
const env = { ...process.env, AF_SCREENSHOTS: directory };
delete env.AF_BASELINES; // screenshots for a reviewer, not a comparison
const result = spawnSync("npx", ["playwright", "test", ...args], { stdio: "inherit", env });
if (result.status !== 0) {
  console.error("e2e-shots: the end-to-end tests failed, so the screenshots are incomplete; fix the tests first");
  process.exit(result.status ?? 1);
}
console.log(`e2e-shots: ${count(directory)} screenshots in ${directory}`);
