// Motion budget (ai-factory-core ADR-0036, spec 063 SC-006): after `vite build`, the motion
// code (its own chunk, named in vite.config.ts) must stay within 55 kB gzip, and no chunk may
// contain the full `motion` component: the catalogue animates only with the lazy `m`
// components under LazyMotion strict. The modules of each chunk come from
// dist/.vite/modules.json, written by the module-list plugin of vite.config.ts. Run by
// `npm run build`.
import { readdirSync, readFileSync } from "node:fs";
import { join } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { gzipSync } from "node:zlib";

export const BUDGET = 55_000; // bytes of gzip
export const CHUNK = /^motion-[\w-]+\.js$/;
// Modules bundled only with the full `motion` component (framer-motion, used by motion/react).
export const FULL_COMPONENT = /^framer-motion\/dist\/[^/]+\/render\/components\/motion\//;

/** Problems of the build in `dist` (empty when it keeps the motion budget). */
export function checkBundle(dist) {
  const assets = join(dist, "assets");
  let files;
  let modules;
  try {
    files = readdirSync(assets).filter((name) => name.endsWith(".js"));
    modules = JSON.parse(readFileSync(join(dist, ".vite/modules.json"), "utf8"));
  } catch (error) {
    return [`${dist}: no build output with .vite/modules.json (${error instanceof Error ? error.message : error}); run npm run build`];
  }
  const problems = [];
  const chunks = files.filter((name) => CHUNK.test(name));
  if (chunks.length !== 1) {
    problems.push(`expected one motion chunk (assets/motion-*.js, named in vite.config.ts), found ${chunks.length}`);
  }
  for (const name of chunks) {
    const size = gzipSync(readFileSync(join(assets, name))).length;
    if (size > BUDGET) {
      problems.push(`${name}: ${(size / 1000).toFixed(1)} kB gzip exceeds the motion budget of ${BUDGET / 1000} kB`);
    }
  }
  for (const [chunk, ids] of Object.entries(modules)) {
    const full = ids.filter((id) => FULL_COMPONENT.test(id));
    if (full.length) {
      problems.push(`${chunk}: bundles the full motion component (${full[0]}); animate with the m components of motion/react-m`);
    }
  }
  return problems;
}

/** Gzip size in bytes of the motion chunk in `dist`. */
export function motionSize(dist) {
  const assets = join(dist, "assets");
  const chunk = readdirSync(assets).find((name) => CHUNK.test(name));
  return chunk ? gzipSync(readFileSync(join(assets, chunk))).length : 0;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const dist = fileURLToPath(new URL("../dist", import.meta.url));
  const problems = checkBundle(dist);
  if (problems.length) {
    console.error("Bundle check failed (scripts/check-bundle.mjs):");
    for (const problem of problems) console.error(`  ${problem}`);
    process.exitCode = 1;
  } else {
    console.log(`motion chunk ${(motionSize(dist) / 1000).toFixed(1)} kB gzip (budget ${BUDGET / 1000} kB)`);
  }
}
