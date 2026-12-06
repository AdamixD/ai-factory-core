// Contract check of the dashboard (ADR-0062 Confirmation: CI fails on a contract the application
// cannot read): validates a dashboard.json against dashboard/dashboard.schema.json (JSON Schema
// 2020-12, the schema the application's types follow). CI runs it on the document it builds.
//
//   node scripts/check-contract.mjs <dashboard.json>
import Ajv2020 from "ajv/dist/2020.js";
import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

export const SCHEMA = resolve(dirname(fileURLToPath(import.meta.url)), "../dashboard.schema.json");

/** The problems of `document` against the schema (empty when it follows the contract). */
export function contractProblems(document) {
  const validate = new Ajv2020({ allErrors: true }).compile(JSON.parse(readFileSync(SCHEMA, "utf8")));
  if (validate(document)) return [];
  return validate.errors.map((error) => `${error.instancePath || "/"} ${error.message}`);
}

if (import.meta.url === pathToFileURL(process.argv[1] ?? "").href) {
  const file = process.argv[2];
  if (!file) {
    console.error("check-contract: usage: node scripts/check-contract.mjs <dashboard.json>");
    process.exit(2);
  }
  const problems = contractProblems(JSON.parse(readFileSync(file, "utf8")));
  for (const problem of problems.slice(0, 20)) console.error(`check-contract: ${file}${problem}`);
  if (problems.length > 0) process.exit(1);
  console.log(`check-contract: ${file} follows dashboard.schema.json`);
}
