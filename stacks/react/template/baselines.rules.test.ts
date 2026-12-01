// @vitest-environment node
// The baseline and screenshot scripts (ai-factory-core spec 061 FR-006, FR-003): what they copy,
// what they refuse and how they stop without their tools.
import { spawnSync } from "node:child_process";
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { afterEach, describe, expect, it } from "vitest";
import { copyChanged } from "./scripts/baselines.mjs";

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
function run(script: string, args: string[], bin = temp()) {
  return spawnSync(process.execPath, [join(here, "scripts", script), ...args], {
    cwd: here,
    encoding: "utf8",
    env: { PATH: bin, HOME: tmpdir() },
  });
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
