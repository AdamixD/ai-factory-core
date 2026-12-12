# Review record: 693-train-register-lists

## Round 1 – 2026-12-12 – `f77bce50`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P1 | spec | scripts/update-pr-branch.sh:52 | FR-004, SC-003 | The fetch from a configured remote with explicit refspecs still updates the remote-tracking refs `refs/remotes/<remote>/<base>` and `<head>` (opportunistic update), so a prediction changes the caller's refs; the snapshot test cannot see it because its tracking refs are always current. | fixed in `2604d1bf` |
| R1-2 | P1 | spec | scripts/tests/test_update_branch.sh:202 | AC US1/4 | No test shows CI `Review record` finding no round-needing merge on a head updated through the ID-list union; `test_check_review_record.py`'s `register_merge` case covers a row merge only. | fixed in `2604d1bf` |
| R1-3 | P2 | standards | scripts/merge-pr.sh:429 | – | The dry run reports every exit 3 of the prediction as a conflict, though `update-pr-branch.sh` also exits 3 when it cannot fetch or on an internal error, without `conflict` on stdout. | fixed in `2604d1bf` |
| R1-4 | P3 | standards | scripts/merge_registers.py:196 | – | `ID_PARTS_RE` repeats `ID_RE` with groups; `id_order()` calls `.groups()` unguarded, so a drift between the two would crash the driver. | fixed in `2604d1bf` |
| R1-5 | P3 | standards | scripts/update-pr-branch.sh:100 | – | The awk takes the reason after the first `: ` past the ID: a `vault:` ID or a table heading with `: ` garbles it; take it after `in table '…': `. | fixed in `2604d1bf` |
| R1-6 | P3 | spec | scripts/tests/test_update_branch.sh:202 | tasks.md T004 | T004 says `check_doc_ids` passes on the head updated with both refining ADRs; case 7b never runs it. | fixed in `2604d1bf` |
| R1-7 | P3 | spec | scripts/update-pr-branch.sh:111 | contracts/update-pr-branch-cli.md | The printed hint says "(the setup line of AGENTS.md)", the contract "(AGENTS.md setup)". | fixed in `2604d1bf` |
| R1-8 | P3 | spec | issue #693 | FR-011 | The issue's body is reworded, but its title still states the old scope. | fixed in `2604d1bf` |

Verdict: blocked

## Round 2 – 2026-12-12 – `2604d1bf`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass

## Round 3 – 2026-12-12 – `9b36800a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

No findings.

Verdict: pass
