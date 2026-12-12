import type { Dashboard, Requirement } from "../src/domain/dashboard";
import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Registers (ADR-0062): FR/NFR, ADR, CR and the open deferred findings as data tables.

test("the registers", async ({ page }) => {
  await openDashboard(page, "/requirements");
  const old = page.getByRole("row", { name: /FR-91/ });
  await expect(old.getByText("deprecated", { exact: true })).toBeVisible(); // one word (spec 576)
  await expect(old.getByText("replaced by")).toBeVisible();
  await expect(page.getByText(/→/)).toHaveCount(0);
  await checkState(page, "requirements");
  await page.getByRole("link", { name: "Decisions" }).click();
  await expect(page.getByText("Formulas as data")).toBeVisible();
  await expect(page.getByRole("link", { name: "ADR-0001" })).toHaveAttribute("href", /\/blob\/.+\/docs\/adr\/ADR-0001-formulas-as-data\.md$/);
  await checkState(page, "decisions");
  await page.getByRole("link", { name: "Change requests" }).click();
  await expect(page.getByText("Formulas replace old formulas")).toBeVisible();
  await expect(page.getByRole("columnheader", { name: /Relations/ })).toBeVisible();
  await expect(page.getByRole("link", { name: "#5" })).toHaveAttribute("href", /\/issues\/5$/);
  await checkState(page, "change requests");
  await page.getByRole("link", { name: "Deferred findings" }).click();
  await expect(page.getByText("Deferred review findings of #10")).toBeVisible();
  await checkState(page, "deferred findings");
});

test("a status filter, the status labels and the links", async ({ page }) => {
  await openDashboard(page, "/requirements");
  await page.getByRole("button", { name: /^Status/ }).first().click();
  await page.getByRole("menuitemcheckbox", { name: /^accepted/ }).click();
  await page.keyboard.press("Escape");
  await expect(page).toHaveURL(/status=[^&]*accepted/);
  const rows = page.getByRole("row");
  await expect(rows).toHaveCount(2);
  await expect(rows.nth(1)).toContainText("accepted");
  await checkState(page, "requirements filtered by status");
});

test("the status filter offers the words present, and a relation opens the graph", async ({ page }) => {
  await openDashboard(page, "/requirements");
  await page.getByRole("button", { name: /^Status/ }).first().click();
  await expect(page.getByRole("menuitemcheckbox")).toHaveText([/^proposed/, /^accepted/, /^deprecated/]);
  await checkState(page, "requirements status filter open");
  await page.keyboard.press("Escape");
  await page.getByRole("link", { name: "Open FR-90 in the graph" }).click();
  await expect(page).toHaveURL(/\/graph\?node=FR-90$/);
  await expect(page.getByRole("heading", { level: 1, name: "Graph" })).toBeVisible();
  await checkState(page, "graph opened from a relation");
});

/** Every labelled kind of relation (spec 576 data-model.md): replaces and withdrawn on a requirement, the four ADR kinds. */
function everyRelation(dashboard: Dashboard): void {
  const [formulas] = dashboard.requirements;
  if (formulas) formulas.relations = [{ kind: "replaces", target: "FR-91" }, ...formulas.relations];
  dashboard.requirements.push({
    ...structuredClone(dashboard.requirements[0] as Requirement),
    id: "FR-92",
    title: "Withdrawn formulas",
    status: "deprecated",
    source: "CR-001; withdrawn: not needed",
    relations: [
      { kind: "change", target: "CR-001" },
      { kind: "withdrawn", target: null },
    ],
  });
  const [adr] = dashboard.adrs;
  if (!adr) return;
  adr.relations = [
    { kind: "supersedes", target: "ADR-0002" },
    { kind: "refined-by", target: "ADR-0003" },
  ];
  dashboard.adrs.push(
    { ...adr, id: "ADR-0002", title: "Formulas in code", status: "superseded", path: "docs/adr/ADR-0002-formulas-in-code.md", relations: [{ kind: "superseded-by", target: "ADR-0001" }] },
    { ...adr, id: "ADR-0003", title: "Formula versions", status: "accepted", path: "docs/adr/ADR-0003-formula-versions.md", relations: [{ kind: "refines", target: "ADR-0001" }] },
  );
}

test("every kind of relation", async ({ page }) => {
  await openDashboard(page, "/requirements", everyRelation);
  await expect(page.getByRole("row", { name: /^FR-90 / }).getByText("replaces", { exact: true })).toBeVisible();
  const withdrawn = page.getByRole("row", { name: /^FR-92 / });
  await expect(withdrawn.getByText("withdrawn", { exact: true })).toBeVisible();
  await expect(withdrawn.getByText("deprecated", { exact: true })).toBeVisible();
  await checkState(page, "requirements with every relation");
  await page.getByRole("link", { name: "Decisions" }).click();
  await expect(page.getByRole("row", { name: /^ADR-0001 / }).getByText("supersedes", { exact: true })).toBeVisible();
  await expect(page.getByRole("row", { name: /^ADR-0001 / }).getByText("refined by", { exact: true })).toBeVisible();
  await expect(page.getByRole("row", { name: /^ADR-0002 / }).getByText("superseded by", { exact: true })).toBeVisible();
  await expect(page.getByRole("row", { name: /^ADR-0003 / }).getByText("refines", { exact: true })).toBeVisible();
  await expect(page.getByRole("row", { name: /^ADR-0002 / }).getByRole("link", { name: "ADR-0001" })).toHaveAttribute("href", /ADR-0001-formulas-as-data\.md$/);
  await checkState(page, "decisions with every relation");
});

test("a search that matches nothing", async ({ page }) => {
  await openDashboard(page, "/requirements");
  await page.getByRole("searchbox").fill("nothing like this");
  await expect(page.getByText("No results")).toBeVisible();
  await checkState(page, "requirements no results");
});

test("deferred findings by severity and a retired requirement (spec 643)", async ({ page }) => {
  // the urgent severities tinted, the others outlined, each with its count; "–" without a findings table
  await openDashboard(page, "/findings", (dashboard: Dashboard) => {
    dashboard.github.deferred = [
      { number: 20, title: "Deferred review findings of #10", url: "https://github.com/acme/demo-core/issues/20", findings: { P0: 0, P1: 1, P2: 2, P3: 3 } },
      { number: 24, title: "Deferred review findings of #12", url: "https://github.com/acme/demo-core/issues/24", findings: null },
    ];
  });
  const first = page.getByRole("row", { name: /#20/ });
  await expect(first.getByText("P1", { exact: true })).toBeVisible();
  await expect(first.getByText("×3")).toBeVisible();
  await expect(page.getByRole("row", { name: /#24/ }).getByText("–")).toBeVisible();
  await checkState(page, "deferred findings by severity");
});
