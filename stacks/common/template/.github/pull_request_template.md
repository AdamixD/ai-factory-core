Closes #<issue>

<!-- Title: `<type>: #<issue> <description>` (NFR-13, GR-GIT-001); it becomes the squash subject.
The type fits the branch (feat/ feat or fix, fix/ and chore/ also ci, test, build, hotfix/ fix);
no scope but `chore(release)` on the release pull request from develop; the description is written for the change.
`<type>!:` when the change is breaking for the repository's consumers (core ADR-0074); a signal of
`check_breaking.py` that is not breaking gets a line `Not breaking: <reason>` here instead. -->

<!--
Full path (any change outside docs/): the spec directory is the record; name it
below and keep the rest short.
Lean path (docs/ only, ai-factory-core ADR-0019): this description is the record; fill every section.
-->

Spec: `specs/<NNN>-<slug>/` (full path) or lean path

## What and why

## IDs
<!-- FR / NFR / ADR this change adds, changes or cites. -->

## Decisions
<!-- Grilling questions and answers (Q → A); required when requirements change. "None" otherwise. -->

## How it was checked
<!-- Commands run and their result; the `Usage:` line of scripts/execution_record.py (core FR-38,
core ADR-0096). Lean path: end with the line
`Review: round <n> at <sha>, verdict <verdict>` written by af-code-review; CI `Review record`
reads it (ADR-0041). -->
