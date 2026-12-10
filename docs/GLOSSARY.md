# Glossary

| Term | Meaning | Source terms |
|---|---|---|
| core | This repository: the process, skills, standards and guardrails shared by all products. | – |
| product | A repository `ai-factory-<name>` built with the process core provides. | – |
| Spec Kit | `github/spec-kit`, the spec-driven development toolkit core builds on. | – |
| preset | Spec Kit primitive that overrides or extends templates and commands; core ships `ai-factory-base` (product constitution, Sources section) and `ai-factory-<stack>` (ADR-0027). | – |
| extension | Spec Kit primitive that adds commands and hooks; core ships the `ai-factory` extension. | – |
| bundle | Spec Kit primitive that names a set of presets and extensions with pinned versions; a local bundle (`speckit/bundles/`) carries no payloads and records the set after its components are installed (ADR-0027). | – |
| pin | The exact Spec Kit version and commit recorded in `.factory/speckit.lock.json`. | – |
| drift | A difference between installed Spec Kit files and the pinned upstream. | – |
| sync pull request | Pull request from the branch `sync/<N>-core-vX.Y.Z` (N: its issue) that brings a core release into a product (core ADR-0064). | – |
| managed layer | Files a product receives from core (prefix `af-`, tracked by hashes); not edited locally. | – |
| local layer | `.factory/local/`; product-specific customisation that sync never touches. | – |
| profile | `.factory/factory.yaml`; describes a repository (kind, stacks); the shape of a product follows from what its stacks provide (ADR-0047). | – |
| guardrail | An organisation rule; severity `must` means an automated CI check. | – |
| grilling | Rounds of questions with recommendations that resolve open decisions before specify. | – |
| grounded input | The result of feature grilling handed to specify: the cited FR, NFR and ADR IDs, the decisions as question/answer pairs, and the scope. | – |
| handoff | A short note of a session's transient state for the next session, kept outside the repository; durable decisions go to ADRs, the register or the spec. | – |
| spec | `specs/<feature>/`; the immutable record of one feature. | – |
| living docs | `docs/`; the current state of the product, updated in the same pull request as the change. | – |
| review axis | A named area of a code review (`spec`, `standards`, `contract`, `data`, later `ui`) with a selection condition, a checklist and a reviewer agent (ADR-0030). | – |
| review round | One review of a branch's HEAD: its SHA, the axes run and the findings with severity P0–P3 and status (ADR-0030). | – |
| review record | `specs/<feature>/review.md`, the review rounds of one feature, checked by CI `Review record` (FR-48). | – |
| narrow round | A round after the third review round, or a technical round: it reviews only the delta, blocks only on a P0 or P1 there (or a new P0 anywhere) and defers new P2 and P3 findings; recorded with `Scope: narrow` (ADR-0056, ADR-0071). | – |
| technical round | A round of `review.md` (full path only), not a review round, whose whole delta is a CI fix or a resolved merge of the base, after a round that did not block; recorded with `Kind: technical – <ci\|base merge>: …`, always narrow, not counted toward the three review rounds; the third and later need `Escalated:` (ADR-0071). | – |
| resolved merge | A merge commit whose tree is not git's own merge of its two parents (resolved conflicts or an edit), or that has more parents; after the last round it needs a round of its own (ADR-0071). | – |
| user-visible defect | Delivered behaviour that breaks an FR, an NFR, an acceptance criterion or a UX MUST rule in a way its user can observe; a review finding of at least P1. A gap a later roadmap item plans is not one (ADR-0056). | – |
| file class | A named set of paths (`source`, `contract`, `data`) declared in `stack.yaml`; selects path-scoped rules and review axes (ADR-0017, ADR-0030). | – |
| router | The skill `af-factory`: reads the repository state, classifies a request, names the path and the next step, and holds the gates; the named skills do the work (FR-04, ADR-0033). | – |
| repository state | The JSON document of `scripts/factory_status.py` (schema 1): profile, stage, branch, feature artefacts, review, step, next, gates, GitHub; read by the router and the dashboard (FR-22). | – |
| dashboard contract | `dashboard.json` (schema 1, `dashboard/dashboard.schema.json`), written by `scripts/factory_dashboard.py`: the repository state, the roadmap, the registers, the specs, the merged changes and the release, the open pull requests with their collisions and the knowledge graph; read by every dashboard view (FR-33, FR-34, ADR-0062). | – |
| collision | Two open pull requests that change the same files or spec directory (`conflict`), share only `merge=union` or `merge=register` files (`union`), or work on the same issue (`same-item`); shown by the dashboard (FR-33). | – |
| source label | The line on each dashboard panel that names where its data comes from and when: "live, 18:52" (the browser read the GitHub REST API), "snapshot of `develop` @ `<sha>`, 17:42" (the CI snapshot) or "local, 18:52" (`factory dashboard`); a panel whose data a live source provides also carries "Refresh" (FR-54, ADR-0084). | – |
| gate | A condition that blocks a step (new work, specify, pull request, merge, a stage move) with a reason, for example unprocessed sources, a missing review round or open deferred review findings (ADR-0054). | – |
| triage | The first handling of a bug report (`af-triage`): reproduce it, then classify it as a defect or a requirements change; an intake issue keeps its type and yields a new Bug or Task (FR-55, ADR-0034, ADR-0079). | – |
| defect | A bug that violates a requirement, an FR or an NFR, that is not deprecated; fixed on the full path with a regression test that fails first; its issue has type Bug (ADR-0034, ADR-0040). | – |
| work item | A unit of planned or reported work: an epic, a user story, a task or a bug; one issue each when it is worked on, typed with the issue type of the same name (ADR-0040, ADR-0043). | – |
| epic | A group of user stories and tasks of one stage or area, `E<n>` in a roadmap; never worked on directly. The current epic is Now's first row and its issue (type Epic) is the parent of its items' issues; in core each stage has one epic (ADR-0044). | – |
| user story | New behaviour a user sees, from an FR, `US-<nn>` in a product's roadmap (in core, a new capability of the factory for its developers); one issue of type User Story, one branch `feat/`, one spec. Not Spec Kit's "User Story N" inside a spec, which is a scenario of the one roadmap item the spec implements. | – |
| task | Planned or requested work that is neither new user-visible behaviour nor a defect: a chore, refactor, documentation, a decision, a change request record, a spike, the P2 acceptance, the P3 derivation, a model change without an FR change, a core sync; `T-<nn>` when it is a roadmap item; issue type Task. | – |
| bug | A report that something does not work; triage makes it a defect (issue type Bug, no roadmap row: its issue number is its ID) or a requirements change (a task). | – |
| intake issue | An issue with the label `intake`, created by `tracker-sync` from an external tracker's ticket (no type, no assignee, the ticket's text between `<!-- jira:start KEY -->` and `<!-- jira:end -->`, following the ticket until an intake session claims it; ADR-0080) or by hand; triage never changes its type: it creates a new Bug or Task whose body starts with `From #<N>` and closes the intake issue (FR-53, FR-55, ADR-0079, ADR-0083). | – |
| technical labels | The platform's own labels, the same in Jira and GitHub and never starting with `af-`: `intake` (an intake ticket taken, an intake issue), `wrong-product` ("not this product": the ticket goes back to Refining), `outside-repo` (a ticket that belongs to no repository; no warning) (ADR-0083). | – |
| conceptual model | A product's `docs/domain-model.md`: its concepts with their system of record, relationships with a verb phrase in both directions and cardinalities, business rules and lifecycles, without keys or types (ADR-0038). | – |
| logical model | A product's `docs/data-model.md` in the data model convention: tables of a kind, columns of a domain, keys, constraints, validation rules, data classes and definitions derived from the conceptual model; the source of truth of the data at every stage, from which `docs/generated/schema.sql` and the data model package are generated (ADR-0038, ADR-0039, ADR-0068). | – |
| system of record | The product or external system that owns a concept's data; another product only references it by a key. | – |
| data class | The sensitivity of a column in the logical model: `personal`, `special` (GDPR art. 9), `confidential`; a column has none, one or several (ADR-0093). | – |
| model change | A change of a column, type, key or relationship after P3 (or a new source version that changes a type); `af-derive-model` makes it, on the full path (ADR-0039). | – |
| invariant vector | A product's `tests/vectors/<invariant>.json`: one business rule's cases as data (`input`, `valid`, an `errorCode` when invalid) that every implementation of the rule must pass – the prototype from P1, the backend from P4 (FR-29, ADR-0016). | – |
| stack package | `stacks/<name>/` in core: a building block of a product with its directory, template, sections, managed files, smoke and `provides:`; it never names another package (ADR-0024, ADR-0047, `stacks/README.md`). | stack |
| capability | What a stack package gives a product, declared in `provides:`: `ui` (a user interface: the prototype stages, the UI skills, file class `ui`) or `api` (a backend, one per product); published to products in `.factory/capabilities.json` (ADR-0047). | – |
| data domain | A named column type of the data model with its physical and logical datatype, length, scale and name suffix, from a domain catalogue; called a domain in erwin and in the data model format, not to be confused with a policy domain (ADR-0068). | – |
| validation rule | A named list of valid values or a range that columns of the data model reference; a closed list is one rule, not an inline enumeration (ADR-0068). | – |
| table kind | The role of a table in the data model: master, transaction, association, event, technical or subtype; it decides its audit columns (ADR-0068). | – |
| data model package | `docs/generated/data-model/`: `model.json`, the 11 CSV files of the erwin Web Portal export and the ER diagrams, generated from `docs/data-model.md` by `scripts/data_model_package.py` and `scripts/data_model_diagram.py` and checked in CI `Data model` (ADR-0068, FR-42). | – |
| public identifier | The `uuid` column `<table>_uid` of a table the API exposes; the contract identifies the table's rows by it, never by the surrogate key `<table>_key` (ADR-0068). | – |
| withdrawal | Work dropped in the chat with the agent at any stage (`af-factory`, `scripts/withdraw.py`): its pull requests close first, then its issue as not planned or its row `dropped`; work merged into `develop` is not withdrawn, and `af-pr` and `af-merge` refuse withdrawn work (FR-51, ADR-0082). | – |
| withdrawal record | The comment a withdrawal leaves on each closed issue and pull request: `Withdrawn by @<login> (on behalf of <name>): <reason>` and the marker `<!-- af-withdrawn -->`, which the rule reads; a row's Notes carry the line without the marker (ADR-0082). | – |
| lead | The session the human talks to (not a person: not the standards owner of `docs/architecture.md`): it greets, grills, decides with the human, starts and follows the workers and runs every gated step after the human's yes in it; it does not implement (FR-59, ADR-0100). | – |
| worker | An agent another agent starts to do a part of the work without talking to the human (ADR-0091), such as a review axis's `af-reviewer`; an item's worker runs in the background in its own worktree and branch from the item's first process step to an open pull request, never asks the human and returns its questions and its report to the lead (FR-59, ADR-0091, ADR-0100). | – |
| greeting | The first reply of a session: an analysis of what changed or needs attention in the repository, GitHub and the worktrees, then one to three recommendations with reasons and an option to add one's own (FR-59, ADR-0099). | – |
| setup list | The section `setup` of the repository state: the steps a repository needs after `factory init`, each `done`, `todo` or `n/a`, done by the agent or the human and checked from the repository or GitHub; a `todo` step keeps the gate `setup-incomplete` closed (FR-60, ADR-0101). | – |
