import Ajv2020 from "ajv/dist/2020.js";
import type { Check } from "@/domain/invariants";

// The vitest runner of the invariant vectors (ai-factory-core FR-29, ADR-0016). It takes the
// vector files and the managed schema as data (src/domain/invariants.test.ts loads them with
// import.meta.glob) and returns every failure with its file, case and expected versus actual.
// Assertions use the error code, never a message.

export interface VectorCase {
  name: string;
  input: unknown;
  valid: boolean;
  errorCode?: string;
}

export interface VectorFile {
  invariant: string;
  rules: string[];
  cases: VectorCase[];
  description?: string;
}

/** Vector files by path, as import.meta.glob returns them. */
export type Files = Record<string, unknown>;

export interface Failure {
  file: string;
  case?: string;
  message: string;
}

/** `../../../tests/vectors/share.json` → `tests/vectors/share.json`. */
export const shortPath = (path: string): string => path.replace(/^(\.\.?\/)+/, "");
const stem = (path: string): string => (path.split("/").pop() ?? path).replace(/\.json$/, "");

/** Schema errors, a name that differs from the file and duplicate case names. */
export function formatFailures(files: Files, schema: object): Failure[] {
  const validate = new Ajv2020({ allErrors: true, strict: true, strictRequired: false }).compile(schema);
  const failures: Failure[] = [];
  for (const [path, data] of Object.entries(files)) {
    const file = shortPath(path);
    if (!validate(data)) {
      for (const error of validate.errors ?? []) {
        failures.push({ file, message: `${error.instancePath || "/"} ${error.message ?? "is invalid"} (invariant-vectors.schema.json)` });
      }
      continue;
    }
    const vector = data as VectorFile;
    if (vector.invariant !== stem(path)) {
      failures.push({ file, message: `invariant "${vector.invariant}" differs from the file name "${stem(path)}"` });
    }
    const seen = new Set<string>();
    for (const { name } of vector.cases) {
      if (seen.has(name)) failures.push({ file, case: name, message: "the case name appears twice" });
      seen.add(name);
    }
  }
  return failures;
}

/** A vector file without a registry entry, and an entry without a file. */
export function parityFailures(files: Files, registry: Record<string, Check>): Failure[] {
  const names = new Map(Object.keys(files).map((path) => [stem(path), shortPath(path)]));
  const failures: Failure[] = [];
  for (const [name, file] of names) {
    if (!Object.hasOwn(registry, name)) {
      failures.push({ file, message: `no entry "${name}" in src/domain/invariants.ts` });
    }
  }
  for (const name of Object.keys(registry)) {
    if (!names.has(name)) {
      failures.push({ file: `tests/vectors/${name}.json`, message: `src/domain/invariants.ts has the entry "${name}" but the vector file does not exist` });
    }
  }
  return failures;
}

/** One case against its check: the validity and the error code must both match. */
export function caseFailure(file: string, vectorCase: VectorCase, check: Check): Failure | null {
  const expected = vectorCase.valid ? "valid" : `invalid with "${vectorCase.errorCode}"`;
  let actual: string;
  try {
    const result = check(vectorCase.input);
    actual = result.valid ? "valid" : `invalid with "${result.errorCode}"`;
  } catch (error) {
    actual = `an error (${error instanceof Error ? error.message : String(error)})`;
  }
  return actual === expected ? null : { file, case: vectorCase.name, message: `expected ${expected}, got ${actual}` };
}

/** Every failure of the vectors against the registry: format, parity and each case. */
export function vectorFailures(files: Files, schema: object, registry: Record<string, Check>): Failure[] {
  const format = formatFailures(files, schema);
  const failures = [...format, ...parityFailures(files, registry)];
  const broken = new Set(format.map((failure) => failure.file));
  for (const [path, data] of Object.entries(files)) {
    const file = shortPath(path);
    const check = registry[stem(path)];
    if (broken.has(file) || !check) continue;
    for (const vectorCase of (data as VectorFile).cases) {
      const failure = caseFailure(file, vectorCase, check);
      if (failure) failures.push(failure);
    }
  }
  return failures;
}

export const describeFailure = ({ file, case: name, message }: Failure): string =>
  `${file}${name === undefined ? "" : ` – case "${name}"`}: ${message}`;
