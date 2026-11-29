---
name: af-requirements
description: "Add, change or withdraw FR/NFR rows in docs/requirements/requirements.md, or update a requirement's status. Use when a requirement is added, changed, withdrawn or implemented, or after grilling settles one."
metadata:
  author: ai-factory-core
---

# af-requirements

`docs/requirements/requirements.md` is the single register that specs, commits and
pull requests cite by ID (FR-06, ADR-0007, constitution III). Its header holds the
format rules; this skill holds the workflow.

## Steps

1. **Classify** each request as one operation:
   - **add**: a new capability (FR) or quality (NFR);
   - **change**: the meaning of an existing row changes;
   - **withdraw**: a row no longer applies;
   - **status**: a row moves along `proposed → accepted → implemented → verified`;
   - **wording**: a fix that keeps the meaning (typo, link, clearer phrasing).
2. **Grill first** for add and change: when the requirement did not come out of a
   grilling session in this conversation, run the `af-grilling` skill before
   writing (ADR-0019).
3. **Number**: the next free ID is one above the highest FR or NFR in the register
   on the current `develop` (`git fetch` first); IDs of deprecated rows stay
   taken.
4. **Write** the rows:
   - **add**: append at the end of its table: short requirement, MoSCoW, roadmap
     phase, acceptance criterion in EARS (`WHEN … THE SYSTEM SHALL …`,
     `IF … THEN THE SYSTEM SHALL …`, `WHILE …`), source (grilling session and
     date, issue or ADR), status `proposed`;
   - **change**: append the new row as in add, written in full in its new
     meaning, with the source `<session or issue>; replaces FR-NN`; set the old
     row's status to `deprecated (→ FR-NN)` pointing to it; the old row's text
     stays;
   - **withdraw**: set the status to `deprecated` and append `; withdrawn:
     <reason>` to the row's source;
   - **status**, **wording**: edit the row in place.
5. **Check the status rule** before saving:
   - `implemented`: set it yourself, only in the pull request that implements
     the requirement (its spec cites the ID), when the row is `accepted`;
   - `accepted`, `verified` and `deprecated` (including through change and
     withdraw): only on the maintainer's explicit instruction in this
     conversation. Otherwise leave the status, and tell the maintainer which
     instruction is needed.
6. **Verify**: run `python3 scripts/ci/check_doc_ids.py` (unique IDs), then
   search the register for every ID you wrote after `→` or `replaces`. Done when
   the check passes and each of those IDs has its row. When `Document IDs` fails
   later because a parallel pull request took the same ID (NFR-05), renumber
   yours to the next free ID and update the references.
7. **Route the change**: when only `docs/` changes, it is the lean path
   (ADR-0019): issue, `docs/<issue>-<slug>` branch, pull request description from
   `.github/pull_request_template.md` with the grilling questions and answers.
   Otherwise the rows travel in the pull request of the feature that needs them.

A row of a closed spec is never edited there; specs cite the register, and the
register is the place that changes.
