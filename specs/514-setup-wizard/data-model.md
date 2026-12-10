# Data model: The setup wizard `af-setup`

The wizard owns no stored data; it reads and writes these.

## Setup list (read)

`setup` of `python3 scripts/factory_status.py --json` (schema 3, spec 513): an ordered list of steps
`issue-types`, `sync-list`, `sync-app`, `actions-policy`, `rulesets`, `jira`, `vscode`, each
`{id, state, actor, check, runbook, reason}`.

| Field | Values | The wizard uses it for |
|---|---|---|
| `state` | `done`, `todo`, `n/a`, `null` | resume at the first `todo`; `null` is named, never treated as `todo` or `done` |
| `actor` | `agent`, `human` | agent: the action after a yes where it changes GitHub; human: one link, one action, the check |
| `runbook` | `<path>#<anchor>` in core | the link (in a product: core's file on GitHub) |
| `reason` | text or `null` | what is missing, said to the human; after the check: why it is still `todo` |

Transitions the wizard causes: `todo` → `done` (step performed, check re-read); `todo` stays `todo` (skip for
now, or a check that still fails); `todo` → `n/a` only through the profile key (before the first commit
written directly; later through a pull request).

## Answers file (written, temporary)

The YAML mapping `factory init --answers` reads (spec 512): `product` (string), `target` (absolute path),
`stacks` (list), `agents` (list). `skip-speckit` is left out (false). Written to a temporary file outside both
repositories, deleted after init.

## Interview values (in the conversation)

| Value | Offered from | Validation |
|---|---|---|
| product name | – (asked) | `^[a-z][a-z0-9-]*$`; `gh repo view <owner>/ai-factory-<name>` fails (not found) |
| owner | `gh repo view --json owner` in core | `gh api users/<owner>` answers |
| visibility | – (asked; no default) | `public` or `private`; public only for a pilot with fictitious data (ADR-0046) |
| stacks | core's `stacks/*/stack.yaml`, minus `common` | each one listed; none allowed |
| agent tools | the profile's agent tools (`claude`, `copilot`) | a non-empty subset |
| target | parent of the directory that holds `git rev-parse --git-common-dir`, + `ai-factory-<name>` | absent or an empty directory |
| Jira | "no" | yes/no |
| Jira site | core's `.factory/factory.yaml` `jira.site` | `https://<host>` |
| Jira project | – (asked) | `^[A-Z][A-Z0-9]+$` |
| Jira label | `af-<name>` | non-empty, no spaces |

## Profile additions (written before the first commit only)

In the new product's `.factory/factory.yaml`: `external-tracker: jira` and the `jira:` block (`site`,
`project`, `label`) replacing `external-tracker: none`; `setup-not-applicable:` entries
(`<step id>: <reason>`) the human asked for during the new-product entry.

## Eval fixture states (support)

| State | Base | Setup list the state script prints |
|---|---|---|
| `resume` | af-factory `p1` (product on `develop`, pushed) | `issue-types` done, `sync-list` todo, `sync-app` todo, `actions-policy` done, `rulesets` n/a, `jira` n/a, `vscode` n/a; one dispatched `develop` run in progress |
| `jira` | `resume` + Jira overlay in the profile | every step done or n/a except `jira` todo ("lacks secret JIRA_TOKEN") |
| `core-new` | af-factory `core` (core clone on `develop`, clean) | core's list without `todo`; `gh repo view <owner>/ai-factory-<name>` not found |
| `jira-env` | `jira` without the Environment `jira` | `jira` todo ("no Environment jira") |
| `complete` | `jira` with `JIRA_TOKEN`, Actions policies unreadable | no `todo`; `actions-policy` unknown |
| `core-worktree` | `core-new`, target a worktree of the clone | as `core-new` |
| `core-dirty` | `core-new` with an uncommitted `README.md` change | as `core-new` |
