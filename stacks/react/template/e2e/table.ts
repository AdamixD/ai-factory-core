import type { Locator } from "@playwright/test";

/** The body rows of a table. */
export function bodyRows(table: Locator): Locator {
  return table.locator("tbody tr");
}
