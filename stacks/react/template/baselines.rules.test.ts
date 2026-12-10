// @vitest-environment node
// The baseline and screenshot scripts (ai-factory-core spec 061 FR-006, FR-003): what they copy,
// what they refuse and how they stop without their tools.
import { spawnSync } from "node:child_process";
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { copyChanged, emulated } from "./scripts/baselines.mjs";

const here = import.meta.dirname;
const scratch: string[] = [];
function temp(): string {
  const dir = mkdtempSync(join(tmpdir(), "af-scripts-"));
  scratch.push(dir);
  return dir;
}
afterEach(() => {
  for (const dir of scratch.splice(0)) rmSync(dir, { recursive: true, force: true });
});

function put(root: string, rel: string, text: string) {
  mkdirSync(join(root, rel, ".."), { recursive: true });
  writeFileSync(join(root, rel), text);
}

/** Run a script with node and a PATH of only `bin` (no gh, docker or npx unless put there). */
function run(script: string, args: string[], bin = temp(), env: Record<string, string> = {}) {
  return spawnSync(process.execPath, [join(here, "scripts", script), ...args], {
    cwd: here,
    encoding: "utf8",
    env: { PATH: bin, HOME: tmpdir(), ...env },
  });
}

/** A fake docker: `info` answers, `run` writes its arguments to `log` and exits with `code`. */
function fakeDocker(log: string, code: number): string {
  const bin = temp();
  writeFileSync(
    join(bin, "docker"),
    `#!/bin/sh\nif [ "$1" = info ]; then exit 0; fi\nfor a in "$@"; do printf '%s\\n' "$a"; done > '${log}'\nexit ${code}\n`,
  );
  chmodSync(join(bin, "docker"), 0o755);
  return bin;
}

describe("copyChanged", () => {
  it("copies only new and changed images", () => {
    const source = temp();
    const target = temp();
    put(source, "tasks.spec.ts/same-light.png", "a");
    put(source, "tasks.spec.ts/changed-light.png", "new");
    put(source, "tasks.spec.ts/new-dark.png", "b");
    put(source, "notes.txt", "not an image");
    put(target, "tasks.spec.ts/same-light.png", "a");
    put(target, "tasks.spec.ts/changed-light.png", "old");
    expect(copyChanged(source, target)).toEqual(["tasks.spec.ts/changed-light.png", "tasks.spec.ts/new-dark.png"]);
    expect(readFileSync(join(target, "tasks.spec.ts/changed-light.png"), "utf8")).toBe("new");
    expect(existsSync(join(target, "notes.txt"))).toBe(false);
  });
});

describe("baselines.mjs", () => {
  it("accept needs a numeric run id", () => {
    const done = run("baselines.mjs", ["accept", "latest"]);
    expect(done.status).toBe(1);
    expect(done.stderr).toContain("usage: npm run e2e:accept -- <run-id>");
  });

  it("accept needs a directory after --into", () => {
    const done = run("baselines.mjs", ["accept", "123", "--into"]);
    expect(done.status).toBe(1);
    expect(done.stderr).toContain("--into needs a directory");
  });

  it("accept stops without the GitHub CLI", () => {
    const done = run("baselines.mjs", ["accept", "123"]);
    expect(done.status).toBe(1);
    expect(done.stderr).toContain("the GitHub CLI `gh` is not installed");
  });

  it("update stops without docker and points to e2e:accept", () => {
    const done = run("baselines.mjs", ["update"]);
    expect(done.status).toBe(1);
    expect(done.stderr).toContain("no container runtime (docker) found");
    expect(done.stderr).toContain("npm run e2e:accept");
  });

  it("update stops when docker is not running", () => {
    const bin = temp();
    writeFileSync(join(bin, "docker"), "#!/bin/sh\nexit 1\n");
    chmodSync(join(bin, "docker"), 0o755);
    const done = run("baselines.mjs", ["update"], bin);
    expect(done.status).toBe(1);
    expect(done.stderr).toContain("docker is installed but not running");
  });
});

// amd64 emulation (ai-factory-core #526): the pinned container is amd64, so any other host emulates it.
// The host says so, since inside the container the process reports x64 either way.
describe("baselines.mjs under emulation", () => {
  it("emulated() is true on a host that is not x64 or that sets AF_E2E_EMULATED=1", () => {
    expect(emulated("arm64", {})).toBe(true);
    expect(emulated("x64", {})).toBe(false);
    expect(emulated("x64", { AF_E2E_EMULATED: "1" })).toBe(true);
    expect(emulated("x64", { AF_E2E_EMULATED: "0" })).toBe(false);
  });

  it("update marks the container, warns before the run and names the next commands when it fails", () => {
    const log = join(temp(), "docker-args");
    const done = run("baselines.mjs", ["update", "--workers=1"], fakeDocker(log, 1), { AF_E2E_EMULATED: "1" });
    const args = readFileSync(log, "utf8").split("\n");
    expect(args[args.indexOf("AF_BASELINES=1") + 1]).toBe("-e");
    expect(args[args.indexOf("AF_BASELINES=1") + 2]).toBe("AF_E2E_EMULATED=1");
    expect(args.join(" ")).toContain("--update-snapshots=changed '--workers=1'");
    expect(done.stdout).toContain("amd64 is emulated on this");
    expect(done.stdout).toContain("may differ from CI's by a few pixels");
    expect(done.status).toBe(1);
    expect(done.stderr).toContain("npm run e2e:update -- --last-failed --workers=1");
    expect(done.stderr).toContain("npm run e2e:accept -- <run-id>");
  });

  it.runIf(process.arch === "x64")("update on an x64 host without the marker leaves it out", () => {
    const log = join(temp(), "docker-args");
    const done = run("baselines.mjs", ["update"], fakeDocker(log, 1));
    expect(readFileSync(log, "utf8")).not.toContain("AF_E2E_EMULATED");
    expect(done.stdout).not.toContain("amd64 is emulated");
    expect(done.stderr).not.toContain("--last-failed");
  });
});

describe("e2e-shots.mjs", () => {
  function fakeNpx(code: number): string {
    const bin = temp();
    writeFileSync(join(bin, "npx"), `#!/bin/sh\nexit ${code}\n`);
    chmodSync(join(bin, "npx"), 0o755);
    return bin;
  }

  it("needs a directory", () => {
    const done = run("e2e-shots.mjs", []);
    expect(done.status).toBe(1);
    expect(done.stderr).toContain("usage: npm run e2e:shots -- <dir>");
  });

  it("fails when the end-to-end tests fail", () => {
    const done = run("e2e-shots.mjs", [join(temp(), "shots")], fakeNpx(1));
    expect(done.status).toBe(1);
    expect(done.stderr).toContain("the end-to-end tests failed");
  });

  it("refuses a directory that is not a screenshot directory", () => {
    const dir = temp();
    put(dir, "package.json", "{}");
    const done = run("e2e-shots.mjs", [dir], fakeNpx(0));
    expect(done.status).toBe(1);
    expect(done.stderr).toContain("not a screenshot directory");
    expect(existsSync(join(dir, "package.json"))).toBe(true);
  });

  it("clears the screenshots of an earlier run", () => {
    const dir = temp();
    put(dir, "light/tasks/old.png", "x");
    const done = run("e2e-shots.mjs", [dir], fakeNpx(0));
    expect(done.status).toBe(0);
    expect(existsSync(join(dir, "light/tasks/old.png"))).toBe(false);
    expect(done.stdout).toContain("0 screenshots");
  });
});
