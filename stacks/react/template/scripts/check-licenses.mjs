// Licence gate (ai-factory-core ADR-0024): every package in package-lock.json must
// carry an allowed licence. Runtime dependencies (they reach the bundle) only
// permissive licences; development dependencies may also be MPL-2.0 (unmodified
// tools such as @axe-core/playwright) and CC-BY-4.0 (browser data); font packages
// may be OFL-1.1 (ADR-0032). A missing or any other licence fails. Legal approval
// stays with each organisation's policy.
import { readFileSync } from "node:fs";
import { pathToFileURL } from "node:url";

const PERMISSIVE = new Set([
  "MIT", "MIT-0", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "0BSD", "CC0-1.0", "BlueOak-1.0.0", "Unlicense",
]);
const DEV_ONLY = new Set(["MPL-2.0", "CC-BY-4.0", "Python-2.0"]);
// Fonts: the SIL Open Font License allows bundling and self-hosting the font files; it is
// accepted only for font packages (ai-factory-core ADR-0032).
const FONT_ONLY = new Set(["OFL-1.1"]);
export const FONT_PACKAGE = /^@fontsource(-variable)?\//;
// Packages whose lockfile entry lacks a licence, reviewed by hand. Keyed by
// name@version, so an upgrade must be reviewed again.
const EXCEPTIONS = {
  "@google/design.md@0.4.0": {
    license: "Apache-2.0",
    evidence: "https://github.com/google-labs-code/design.md/blob/9bf8eae67128b6cc55ad9bf86665767deb4c11cd/LICENSE",
  },
  "format@0.2.2": {
    license: "MIT",
    evidence: "legacy `licenses: [{type: MIT}]` in its package.json; https://github.com/samsonjs/format",
  },
};

export function allowed(expression, dev, font) {
  // SPDX: "(A OR B)" passes when one side passes; "A AND B" needs both.
  const text = expression.replace(/[()]/g, " ").trim();
  if (/\sAND\s/.test(text)) return text.split(/\s+AND\s+/).every((part) => allowed(part, dev, font));
  return text
    .split(/\s+OR\s+/)
    .some((id) => PERMISSIVE.has(id) || (dev && DEV_ONLY.has(id)) || (font && FONT_ONLY.has(id)));
}

/** Packages of a package-lock.json object whose licence is not allowed. */
export function licenceProblems(lock) {
  const problems = [];
  for (const [path, meta] of Object.entries(lock.packages ?? {})) {
    if (!path) continue; // the project itself
    const name = path.slice(path.lastIndexOf("node_modules/") + "node_modules/".length);
    const dev = meta.dev === true || meta.devOptional === true;
    const license = meta.license ?? EXCEPTIONS[`${name}@${meta.version}`]?.license;
    if (typeof license !== "string" || !allowed(license, dev, FONT_PACKAGE.test(name))) {
      problems.push(`${name}@${meta.version}: ${license ?? "no licence"} (${dev ? "development" : "runtime"} dependency)`);
    }
  }
  return problems;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const lock = JSON.parse(readFileSync(new URL("../package-lock.json", import.meta.url), "utf8"));
  const problems = licenceProblems(lock);
  if (problems.length) {
    console.error("Licences outside the allow-list (scripts/check-licenses.mjs):");
    for (const problem of problems) console.error(`  ${problem}`);
    process.exitCode = 1;
  } else {
    console.log(`licences ok: ${Object.keys(lock.packages ?? {}).length - 1} packages`);
  }
}
