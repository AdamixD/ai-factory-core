import type { Dashboard } from "../src/domain/dashboard";
import { ESCALATION_553, technicalRounds } from "../src/test/rounds";
import { jiraTracker } from "../src/test/tracker";
import { openDashboard } from "./scenario";
import { checkState, expect, test } from "./state";

// Delivery and the execution card (FR-37, ADR-0097; spec 237): the window's aggregates with their
// sample sizes, and how one pull request or item went; the agents' cost at list prices (spec 524).

test("delivery since the latest release", async ({ page }) => {
  await openDashboard(page, "/delivery");
  await expect(page.getByRole("heading", { level: 1, name: "Delivery" })).toBeVisible();
  await expect(page.getByText("Released 55 d 22 h ago")).toBeVisible();
  await expect(page.getByRole("region", { name: "Agent cost" })).toBeVisible();
  await checkState(page, "delivery since the release");
  const cost = page.getByRole("region", { name: "Agent cost" });
  await cost.scrollIntoViewIfNeeded();
  await expect(cost.getByText("n = 1 · 3 merged pull requests without a cost").first()).toBeVisible();
  await checkState(page, "delivery agent cost");
  const merged = page.getByRole("table", { name: "Merged pull requests" });
  await merged.scrollIntoViewIfNeeded();
  await expect(merged.getByRole("columnheader", { name: "Cost" })).toBeVisible();
  await checkState(page, "delivery merged pull requests with their cost");
  await page.getByRole("button", { name: "90 days" }).click();
  await expect(page).toHaveURL(/window=90d/);
  await expect(page.getByText("0.1 per week")).toBeVisible();
  await checkState(page, "delivery in 90 days");
});

test("delivery filtered by epic (spec 620)", async ({ page }) => {
  await openDashboard(page, `/delivery?window=90d&epic=${encodeURIComponent('["#40"]')}`);
  const merged = page.getByRole("table", { name: "Merged pull requests" });
  await expect(merged.getByRole("row")).toHaveCount(2);
  await merged.scrollIntoViewIfNeeded();
  await expect(merged.getByRole("link", { name: "#24: Rounding error" })).toBeVisible();
  await checkState(page, "delivery filtered by epic");
});

test("the Jira key after the item and the epic (spec 621)", async ({ page }) => {
  const withJira = (dashboard: Dashboard) => {
    dashboard.tracker = jiraTracker();
  };
  await openDashboard(page, "/delivery?window=90d", withJira);
  const merged = page.getByRole("table", { name: "Merged pull requests" });
  await merged.scrollIntoViewIfNeeded();
  await expect(merged.getByRole("link", { name: "Jira ticket FIN-7" })).toBeVisible();
  await checkState(page, "delivery with Jira keys");
  await openDashboard(page, "/delivery/execution?pr=14", withJira);
  const card = page.getByRole("region", { name: /Pull request #14/ });
  await expect(card.getByRole("link", { name: "Jira ticket FIN-8" })).toBeVisible();
  await checkState(page, "execution card with Jira keys");
});

test("the Jira keys are missing (spec 621)", async ({ page }) => {
  await openDashboard(page, "/delivery", (dashboard) => {
    dashboard.tracker = jiraTracker("offline");
  });
  await expect(page.getByText("Jira keys: offline")).toBeVisible();
  await checkState(page, "delivery without Jira keys");
});

test("a merged pull request whose branch names no issue (spec 620)", async ({ page }) => {
  const withoutIssue = (dashboard: Dashboard) => {
    const fact = dashboard.delivery.pull_requests.find((candidate) => candidate.number === 13);
    if (fact) Object.assign(fact, { issue: null, item: null });
  };
  await openDashboard(page, "/delivery/execution?pr=13", withoutIssue);
  const card = page.getByRole("region", { name: /Pull request #13/ });
  await expect(card).toBeVisible();
  await expect(card.getByRole("link", { name: /^(Item|Epic) / })).toHaveCount(0);
  await checkState(page, "execution card of a pull request without an issue");
  await openDashboard(page, "/delivery?window=90d", withoutIssue);
  const merged = page.getByRole("table", { name: "Merged pull requests" });
  await merged.scrollIntoViewIfNeeded();
  const row = merged.getByRole("row", { name: /#13/ });
  await expect(row.getByText("–", { exact: true })).toHaveCount(2);
  await checkState(page, "delivery with a pull request without an issue");
});

test("delivery in the last 7 days, restored from the URL", async ({ page }) => {
  // spec 577: the last week shows its counts, no rate per week (CR-030)
  await openDashboard(page, "/delivery?window=7d");
  await expect(page.getByRole("button", { name: "7 days" })).toHaveAttribute("aria-pressed", "true");
  await expect(page.getByText("n = 2").first()).toBeVisible();
  await expect(page.getByText(/per week/)).toHaveCount(0);
  await checkState(page, "delivery in 7 days");
});

test("delivery in the last day without a merge", async ({ page }) => {
  // spec 577 edge case: no merge in the last day gives counts of 0 and "No sample" with n = 0, never a missing window
  await openDashboard(page, "/delivery?window=1d");
  await expect(page.getByRole("button", { name: "1 day" })).toHaveAttribute("aria-pressed", "true");
  await expect(page.getByText("No sample").first()).toBeVisible();
  await expect(page.getByText(/per week/)).toHaveCount(0);
  await checkState(page, "delivery in 1 day");
});

test("delivery since a release 3 days ago shows counts, not rates", async ({ page }) => {
  // spec 577 AC US2/3: a release window of at most 7 days has no rate per week (CR-030); the window
  // is what the contract script writes for v0.1.0 tagged 3 days before generated.at (only #13 merged since)
  await openDashboard(page, "/delivery", (dashboard) => {
    if (dashboard.release.latest) dashboard.release.latest.date = "2026-01-12T08:50:00Z";
    const release = dashboard.delivery.windows.find((period) => period.id === "release");
    if (release)
      Object.assign(release, {
        start: "2026-01-12T08:50:00Z",
        seconds: 3 * 86400,
        release: { tag: "v0.1.0", date: "2026-01-12T08:50:00Z" },
        merges: 1,
        releases: 0,
        lead_time: { median: 7200, n: 1, reason: null },
        restore: { median: null, n: 0, reason: null },
        change_failure: { bugs: 0, features: 0, reason: null },
        review: { first_pass: { passed: 0, n: 0 }, rounds: { total: 0, n: 0 }, findings: { P0: 0, P1: 0, n: 0 } },
        cost: { total: null, median: null, n: 0, without: 1, reason: null },
      });
  });
  await expect(page.getByText("Released 3 d ago")).toBeVisible();
  await expect(page.getByText(/per week/)).toHaveCount(0);
  await checkState(page, "delivery since a release 3 days ago");
});

test.describe("on a phone", () => {
  test.use({ viewport: { width: 375, height: 812 } });

  test("delivery's window is chosen from a select", async ({ page }) => {
    await openDashboard(page, "/delivery");
    await expect(page.getByText("Released 55 d 22 h ago")).toBeVisible();
    await expect(page.getByRole("group", { name: "Window" })).toBeHidden();
    const choice = page.getByRole("combobox", { name: "Window" });
    await expect(choice).toBeVisible();
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
    expect(overflow, "sideways scroll in px").toBeLessThanOrEqual(0);
    await checkState(page, "delivery on a phone");
    await choice.click();
    // the list is as wide as its longest window, so "Since the latest release" is not cut off
    await expect(page.getByRole("option", { name: "Since the latest release" })).toBeVisible();
    await checkState(page, "delivery's window select open on a phone");
    await page.getByRole("option", { name: "7 days" }).click();
    await expect(page).toHaveURL(/window=7d/);
    await expect(choice).toHaveText(/7 days/);
    await expect(page.getByText(/per week/)).toHaveCount(0);
  });
});

test("delivery without GitHub", async ({ page }) => {
  await openDashboard(page, "/delivery", (dashboard) => {
    const reason = "gh (GitHub CLI) is not installed";
    dashboard.delivery.sources = {
      pull_requests: { available: false, reason, truncated: false },
      issues: { available: false, reason, typed: false },
      runs: { available: false, reason, oldest: null },
    };
    for (const window of dashboard.delivery.windows) {
      window.lead_time = { median: null, n: null, reason };
      window.restore = { median: null, n: null, reason };
      window.change_failure = { ...window.change_failure, bugs: null, reason };
    }
    Object.assign(dashboard.github, { available: false, reason, pull_requests: [], deferred: [], bugs: [] });
  });
  await expect(page.getByText("Some GitHub data is unavailable")).toBeVisible();
  await checkState(page, "delivery without github");
});

test("delivery without a release tag, and a window without a sample", async ({ page }) => {
  await openDashboard(page, "/delivery", (dashboard) => {
    const release = dashboard.delivery.windows.find((period) => period.id === "release");
    const month = dashboard.delivery.windows.find((period) => period.id === "30");
    // what the contract script writes without a tag (scripts/factory_dashboard.py, delivery_window)
    if (release)
      Object.assign(release, {
        start: null,
        release: null,
        seconds: null,
        merges: null,
        releases: null,
        lead_time: { median: null, n: null, reason: "no release tag" },
        restore: { median: null, n: null, reason: "no release tag" },
        change_failure: { bugs: null, features: null, reason: "no release tag" },
        review: { first_pass: null, rounds: null, findings: null },
        cost: { total: null, median: null, n: null, without: null, reason: "no release tag" },
      });
    if (month) {
      month.lead_time = { median: null, n: 0, reason: null };
      month.restore = { median: null, n: 0, reason: null };
      month.change_failure = { bugs: 0, features: 0, reason: null };
      month.review = { first_pass: { passed: 0, n: 0 }, rounds: { total: 0, n: 0 }, findings: { P0: 0, P1: 0, n: 0 } };
      month.cost = { total: null, median: null, n: 0, without: 0, reason: null };
    }
  });
  await expect(page.getByText(/There is no release tag yet/)).toBeVisible();
  await expect(page.getByRole("heading", { name: "Flow" })).toHaveCount(0);
  await checkState(page, "delivery without a release tag");
  await page.getByRole("button", { name: "30 days" }).click();
  await expect(page.getByText("No sample").first()).toBeVisible();
  await checkState(page, "delivery without a sample");
  const cost = page.getByRole("region", { name: "Agent cost" });
  await cost.scrollIntoViewIfNeeded();
  await expect(cost.getByText("No sample").first()).toBeVisible();
  await checkState(page, "delivery agent cost without a sample");
});

test("the execution card of a pull request with its record", async ({ page }) => {
  await openDashboard(page, "/delivery/execution?pr=10");
  await expect(page.getByRole("region", { name: /Pull request #10/ })).toBeVisible();
  await expect(page.getByRole("table", { name: "Spec Kit steps" })).toBeVisible();
  await checkState(page, "execution card with a record");
  const tokens = page.getByRole("table", { name: "Tokens and cost" });
  await tokens.scrollIntoViewIfNeeded();
  await expect(page.getByText("Total cost: $23.28–$23.45")).toBeVisible();
  await checkState(page, "execution card tokens and a cost range");
});

test("the execution card with a technical and an escalated round", async ({ page }) => {
  // PR #553's record (spec 565), with a long reason and escalation that wrap in their cells (AC US2/2)
  await openDashboard(page, "/delivery/execution?pr=10", technicalRounds);
  const review = page.getByRole("table", { name: "Review" });
  await review.scrollIntoViewIfNeeded();
  await expect(page.getByText("4 review rounds, 1 technical round")).toBeVisible();
  await expect(review.getByText("Technical – CI")).toBeVisible();
  await expect(review.getByText(ESCALATION_553)).toBeVisible();
  await checkState(page, "execution card with a technical and an escalated round");
});

test("the execution card of a version 1 record with a start from the feature hook", async ({ page }) => {
  await openDashboard(page, "/delivery/execution?pr=10", (dashboard) => {
    const fact = dashboard.delivery.pull_requests.find((candidate) => candidate.number === 10);
    if (!fact?.usage.steps) return;
    // a record written before version 2 lists six steps (spec 525 AC US3/5); specify started by its hook (AC US2/3)
    fact.usage.steps = fact.usage.steps.filter((step) => step.step !== "review");
    const [specify] = fact.usage.steps;
    if (specify) specify.source = "hook";
    const implement = fact.usage.steps.find((step) => step.step === "implement");
    if (implement) implement.seconds = 252000; // without a review step, implement runs to the merge (Jan 5, 10:00)
  });
  const steps = page.getByRole("table", { name: "Spec Kit steps" });
  await steps.scrollIntoViewIfNeeded();
  await expect(steps.getByText("feature hook, approximate")).toBeVisible();
  await expect(steps.getByRole("row")).toHaveCount(7);
  await checkState(page, "execution card of a version 1 record");
});

test("the execution card with an exact cost", async ({ page }) => {
  await openDashboard(page, "/delivery/execution?pr=10", (dashboard) => {
    const fact = dashboard.delivery.pull_requests.find((candidate) => candidate.number === 10);
    const [claude] = fact?.usage.tools ?? [];
    if (!fact || !claude) return;
    // a record with the 5-minute / 1-hour split and no long-prompt tier prices exactly (spec 524)
    claude.cost = { low: 31.5, high: 31.5, as_of: "2026-12-01", reason: null };
    fact.usage.cost = { ...claude.cost };
  });
  const tokens = page.getByRole("table", { name: "Tokens and cost" });
  await tokens.scrollIntoViewIfNeeded();
  await expect(page.getByText("Total cost: $31.50")).toBeVisible();
  await checkState(page, "execution card with an exact cost");
});

test("the execution card with an unknown cost and a step under a minute", async ({ page }) => {
  await openDashboard(page, "/delivery/execution?pr=10", (dashboard) => {
    const fact = dashboard.delivery.pull_requests.find((candidate) => candidate.number === 10);
    if (!fact) return;
    const reason = "no price for model gpt-5";
    const [claude, copilot] = fact.usage.tools;
    if (claude) claude.cost = { low: 23.275, high: 23.4455, as_of: "2026-12-01", reason: null };
    if (copilot) {
      // a measured Copilot tool whose model has no price: the total names it (spec 524 FR-009)
      Object.assign(copilot, { status: "measured", models: ["gpt-5"], input_tokens: 1200, output_tokens: 300, cache_read_tokens: 0, cache_write_tokens: 0, tokens: 1500, requests: 4 });
      copilot.cost = { low: null, high: null, as_of: null, reason };
    }
    fact.usage.cost = { low: null, high: null, as_of: null, reason: `copilot: ${reason}` };
    const plan = fact.usage.steps?.find((step) => step.step === "plan");
    if (plan) plan.seconds = 30;
  });
  await expect(page.getByRole("table", { name: "Spec Kit steps" }).getByText("< 1 min")).toBeVisible();
  await page.getByRole("table", { name: "Spec Kit steps" }).scrollIntoViewIfNeeded();
  await checkState(page, "execution card with a step under a minute");
  const tokens = page.getByRole("table", { name: "Tokens and cost" });
  await tokens.scrollIntoViewIfNeeded();
  await expect(tokens.getByText("unknown – no price for model gpt-5")).toBeVisible();
  await expect(page.getByText("Total cost unknown – copilot: no price for model gpt-5.")).toBeVisible();
  await checkState(page, "execution card with an unknown cost");
});

test("the execution card of a lean pull request and of one without data", async ({ page }) => {
  await openDashboard(page, "/delivery/execution?pr=11");
  await expect(page.getByText("Round 2 – from the lean path's review line.")).toBeVisible();
  await checkState(page, "execution card of a lean pull request");
  await page.goto("/#/delivery/execution?pr=13");
  await expect(page.getByText("No data: no execution record and no Usage: line.").first()).toBeVisible();
  await checkState(page, "execution card without data");
});

test("the execution cards of an item, opened from the plan", async ({ page }) => {
  await openDashboard(page, "/plan");
  await page.getByRole("link", { name: "Execution card of US-04" }).click();
  await expect(page).toHaveURL(/delivery\/execution\?item=US-04/);
  await expect(page.getByRole("region", { name: /Pull request #/ })).toHaveCount(3);
  await checkState(page, "execution cards of an item");
});

test("an unknown pull request", async ({ page }) => {
  await openDashboard(page, "/delivery/execution?pr=99");
  await expect(page.getByText("No pull request #99 in the dashboard")).toBeVisible();
  await checkState(page, "execution card not found");
});

test("delivery trends against the previous window (spec 643)", async ({ page }) => {
  // a longer lead time than the week before is worse; a merge count without an earlier one says why
  await openDashboard(page, "/delivery?window=7d", (dashboard: Dashboard) => {
    const week = dashboard.delivery.windows.find((window) => window.id === "7");
    if (week?.previous) {
      week.previous.lead_time = { median: 3600, n: 1, reason: null };
      week.previous.merges = null;
    }
  });
  await expect(page.getByText("+1 h, worse ·")).toBeVisible();
  await expect(page.getByText("No comparison: no earlier value").first()).toBeVisible();
  await checkState(page, "delivery trends worse and unknown");
});
