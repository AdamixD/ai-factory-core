// Visual baselines (ai-factory-core spec 061, ADR-0037): the approved screenshots in
// e2e/__screenshots__/ are rendered on Linux only, in the Playwright container pinned below, so
// CI and every developer get the same pixels. The dashboard's copy of the template's script: the
// container mounts the whole repository, since the dashboard reads the catalogue from stacks/.
//
//   npm run e2e:accept -- <run-id> [--into <dir>]   take the `baselines` artefact of a CI run
//                                                   (needs the GitHub CLI `gh`, no container)
//   npm run e2e:update [-- <playwright arguments>]  render them here in the container (needs docker)
//   npm run e2e:update -- --last-failed --workers=1 rerun only the tests that failed, one at a time
//
// The container is amd64 like CI; on any other host (Apple silicon) it runs emulated: slower, and
// its images may differ from CI's by a few pixels, so CI's are preferred (ai-factory-core #526).
// The image digest must equal the one in the CI workflow; its tag must equal the
// @playwright/test pin in package.json (core test scripts/tests/test_playwright_pins.py).
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { copyFileSync, existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join, relative, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

export const IMAGE =
  "mcr.microsoft.com/playwright:v1.65.1-noble@sha256:1507cbfc550a63a6b7396791ca4f00df17beb56342d2447b3f106c306f525579";
export const ARTEFACT = "baselines";
export const WEB = resolve(dirname(fileURLToPath(import.meta.url)), "..");
export const SCREENSHOTS = join(WEB, "e2e", "__screenshots__");

/** The host runs the amd64 container emulated: it is not x64, or says so (a Node under Rosetta reports x64). */
export function emulated(arch, env) {
  return arch !== "x64" || env.AF_E2E_EMULATED === "1";
}

function fail(message) {
  console.error(`baselines: ${message}`);
  process.exit(1);
}

/** Every file under `root`, as paths relative to it. */
function files(root) {
  if (!existsSync(root)) return [];
  const found = [];
  for (const name of readdirSync(root)) {
    const full = join(root, name);
    if (statSync(full).isDirectory()) found.push(...files(full).map((inner) => join(name, inner)));
    else found.push(name);
  }
  return found.sort();
}

const digest = (file) => createHash("sha256").update(readFileSync(file)).digest("hex");

/** Copy the PNG files of `source` that are new or different into `target`; return their paths. */
export function copyChanged(source, target) {
  const changed = [];
  for (const file of files(source).filter((name) => name.endsWith(".png"))) {
    const from = join(source, file);
    const to = join(target, file);
    if (existsSync(to) && digest(from) === digest(to)) continue;
    mkdirSync(dirname(to), { recursive: true });
    copyFileSync(from, to);
    changed.push(file);
  }
  return changed;
}

function accept(args) {
  const run = args[0];
  if (!run || !/^\d+$/.test(run)) fail("usage: npm run e2e:accept -- <run-id> [--into <dir>] (the id of a CI run, from its URL)");
  const at = args.indexOf("--into");
  const target = at === -1 ? SCREENSHOTS : resolve(args[at + 1] ?? fail("--into needs a directory"));
  const scratch = mkdtempSync(join(tmpdir(), "af-baselines-"));
  try {
    const result = spawnSync("gh", ["run", "download", run, "--name", ARTEFACT, "--dir", scratch], { stdio: "inherit" });
    if (result.error || result.status !== 0) rmSync(scratch, { recursive: true, force: true });
    if (result.error) fail("the GitHub CLI `gh` is not installed; install it or render the baselines with npm run e2e:update");
    if (result.status !== 0) fail(`gh run download ${run} failed: the run has no artefact "${ARTEFACT}" (it is uploaded only when the comparison fails) or has expired`);
    const changed = copyChanged(scratch, target);
    if (changed.length === 0) console.log("baselines: no image changed");
    for (const file of changed) console.log(`baselines: updated ${relative(process.cwd(), join(target, file))}`);
    console.log("baselines: review the images (git diff shows them), then commit them in this pull request");
  } finally {
    rmSync(scratch, { recursive: true, force: true });
  }
}

function update(args) {
  const docker = spawnSync("docker", ["info"], { stdio: "ignore" });
  if (docker.error) {
    fail("no container runtime (docker) found. Baselines are rendered only on Linux in the pinned container; " +
      "push the branch and take them from the CI run with npm run e2e:accept -- <run-id>");
  }
  if (docker.status !== 0) fail("docker is installed but not running; start it, or take the baselines from CI with npm run e2e:accept -- <run-id>");
  // node_modules for Linux live in a named volume, so the host's own install is left alone.
  const volume = `af-web-node-modules-${createHash("sha256").update(WEB).digest("hex").slice(0, 12)}`;
  const emulation = emulated(process.arch, process.env);
  if (emulation) {
    console.log(`baselines: amd64 is emulated on this ${process.arch} host: the run is slower, and its images may differ ` +
      "from CI's by a few pixels; CI's images are preferred (npm run e2e:accept -- <run-id>)");
  }
  const command = ["npm ci --no-audit --no-fund", `npx playwright test --update-snapshots=changed ${args.map((a) => `'${a.replaceAll("'", "'\\''")}'`).join(" ")}`].join(" && ");
  // The dashboard reads the UI catalogue from ../stacks/react/catalogue: mount the repository.
  const result = spawnSync(
    "docker",
    ["run", "--rm", "--platform", "linux/amd64", "--ipc=host", "--init", "-v", `${resolve(WEB, "..")}:/repo`, "-v", `${volume}:/repo/dashboard/node_modules`, "-w", "/repo/dashboard",
      "-e", "AF_BASELINES=1", ...(emulation ? ["-e", "AF_E2E_EMULATED=1"] : []), IMAGE, "bash", "-c", command],
    { stdio: "inherit" },
  );
  if (result.status !== 0) {
    fail("the end-to-end tests failed in the container; fix them, then run npm run e2e:update again" + (emulation
      ? ". Under emulation, rerun only the failed tests, one at a time: npm run e2e:update -- --last-failed --workers=1; " +
        "or take CI's images: npm run e2e:accept -- <run-id>"
      : ""));
  }
  console.log("baselines: review the changed images (git status, git diff), then commit them in this pull request");
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [verb, ...args] = process.argv.slice(2);
  if (verb === "accept") accept(args);
  else if (verb === "update") update(args);
  else fail("usage: node scripts/baselines.mjs accept <run-id> [--into <dir>] | update [<playwright arguments>]");
}
