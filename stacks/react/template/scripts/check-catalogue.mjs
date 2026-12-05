// UI catalogue lock (ai-factory-core ADR-0031, ADR-0036, FR-20): every file in
// web/src/components/ui/, web/src/components/blocks/ and web/src/styles/ must be listed in
// ../.factory/ui.lock.json with the same SHA-256, and every listed file must exist. The
// catalogue (components, blocks, stylesheet) is owned by core: products never change it.
// Styles live only there: a stylesheet elsewhere under web/, or a <style> element or a
// stylesheet link in web/index.html, could override the organisation tokens.
// Run by `npm run lint`; product CI also rejects pull requests that change these files.
import { createHash } from "node:crypto";
import { readdirSync, readFileSync, statSync } from "node:fs";
import { join, relative, sep } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

export const LOCK = ".factory/ui.lock.json";
export const OWNED = ["web/src/components/ui", "web/src/components/blocks", "web/src/styles"];
const STYLESHEET = /\.(css|scss|sass|less|styl|pcss)$/i;
const ADVICE =
  "the UI catalogue is owned by ai-factory-core: restore the file (git checkout) and request the change in core";

// Generated or installed directories of web/ that hold no source.
const SKIPPED = new Set(["node_modules", "dist", "coverage", "playwright-report", "test-results", ".vite"]);

function walk(directory) {
  let entries;
  try {
    entries = readdirSync(directory, { withFileTypes: true });
  } catch (error) {
    if (error?.code === "ENOENT") return []; // a missing directory holds no files
    throw error;
  }
  return entries.flatMap((entry) => {
    const path = join(directory, entry.name);
    if (entry.isDirectory()) return SKIPPED.has(entry.name) ? [] : walk(path);
    return [path];
  });
}

/** Problems of the repository at `root` against its catalogue lock (empty when it matches). */
export function checkCatalogue(root) {
  let lock;
  try {
    lock = JSON.parse(readFileSync(join(root, LOCK), "utf8"));
  } catch (error) {
    return [`${LOCK}: missing or not valid JSON (${error instanceof Error ? error.message : error}); ${ADVICE}`];
  }
  const files = lock?.files;
  if (lock?.schema !== 1 || typeof files !== "object" || files === null) {
    return [`${LOCK}: expected {"schema": 1, "files": {...}}; ${ADVICE}`];
  }
  const problems = [];
  const owned = (rel) => OWNED.some((dir) => rel.startsWith(`${dir}/`));
  for (const rel of Object.keys(files)) {
    if (!owned(rel)) problems.push(`${LOCK}: ${rel} is outside ${OWNED.join(" and ")}; ${ADVICE}`);
  }
  const present = new Set();
  for (const dir of OWNED) {
    for (const path of walk(join(root, dir))) {
      const rel = relative(root, path).split(sep).join("/");
      present.add(rel);
      if (!(rel in files)) {
        problems.push(`${rel}: not part of the catalogue (added in the product); ${ADVICE}`);
        continue;
      }
      const hash = createHash("sha256").update(readFileSync(path)).digest("hex");
      if (hash !== files[rel]) problems.push(`${rel}: changed in the product; ${ADVICE}`);
    }
  }
  for (const rel of Object.keys(files)) {
    if (owned(rel) && !present.has(rel)) problems.push(`${rel}: missing (removed in the product); ${ADVICE}`);
  }
  for (const path of walk(join(root, "web"))) {
    const rel = relative(root, path).split(sep).join("/");
    if (STYLESHEET.test(rel) && !owned(rel)) {
      problems.push(`${rel}: a stylesheet outside web/src/styles/; style with the catalogue's theme classes`);
    }
  }
  let html = "";
  try {
    html = readFileSync(join(root, "web/index.html"), "utf8");
  } catch (error) {
    if (error?.code !== "ENOENT") throw error; // no index.html: nothing to check
  }
  if (/<style[\s>]/i.test(html) || /<link\b[^>]*\brel\s*=\s*["']?[^"'>]*stylesheet/i.test(html)) {
    problems.push("web/index.html: a <style> element or a stylesheet link; styles come only from web/src/styles/");
  }
  return problems.sort();
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const root = fileURLToPath(new URL("../..", import.meta.url));
  if (!statSync(join(root, "web")).isDirectory()) throw new Error(`${root} has no web/ directory`);
  const problems = checkCatalogue(root);
  if (problems.length) {
    console.error("UI catalogue check failed (scripts/check-catalogue.mjs):");
    for (const problem of problems) console.error(`  ${problem}`);
    process.exitCode = 1;
  } else {
    console.log(`UI catalogue matches ${LOCK}`);
  }
}
