# Architecture Decision Records

Format: MADR 4.0, one file per decision, `ADR-NNNN-kebab-title.md`.

- Frontmatter: `status`, `date`, `decision-date`, `deciders`, `supersedes`, `superseded-by`, and
  `refines` (optional: the ADRs this one narrows or extends while they stay in force, #354).
- A new ADR is `proposed`; only the owner changes its status.
- Numbers are the next free number (`python3 scripts/next_id.py --kind ADR`: `develop`, every open pull request, local and remote branch and worktree, ADR-0069, ADR-0119) and are never reused. Decisions are not rewritten – a new ADR supersedes the old one.
- CI (`scripts/ci/check_doc_ids.py`) checks that numbers are unique and that this index lists every ADR with its current status.
  It also checks that `supersedes`, `superseded-by` and `refines` name existing ADRs, that `superseded-by` and
  `supersedes` match (for an accepted ADR both ways) and that a `superseded` ADR names its successor; and it
  derives "Refined by": the ADRs whose `refines` name the row, ascending, `–` when none (#354).

## Decisions from the design vault
ADR-0001 adopted the accepted vault decisions as a baseline. Their full records were
migrated later (F1.7); a migrated ADR names its `vault:ADR-NNNN` in "More Information".

| Vault ID | Repository ADR |
|---|---|
| vault:ADR-0002 | ADR-0005 |
| vault:ADR-0005 | ADR-0006 |
| vault:ADR-0006 | ADR-0007 |
| vault:ADR-0008 | ADR-0008 |
| vault:ADR-0012 | ADR-0009 |
| vault:ADR-0013 | ADR-0010 |
| vault:ADR-0014 | ADR-0011 |
| vault:ADR-0016 | ADR-0012 |
| vault:ADR-0017 | ADR-0013 |
| vault:ADR-0018 | ADR-0014 |
| vault:ADR-0019 | ADR-0015 |
| vault:ADR-0021 | ADR-0002 |
| vault:ADR-0022 | ADR-0016 |
| vault:ADR-0023 | ADR-0017 |
| vault:ADR-0024 | ADR-0048 |
| vault:ADR-0025 | ADR-0049 |
| vault:ADR-0026 | ADR-0047 |
| vault:ADR-0027 | ADR-0055 |
| vault:ADR-0032 | ADR-0078 |
| vault:ADR-0033 | ADR-0079 |
| vault:ADR-0034 | ADR-0080 |
| vault:ADR-0035 | ADR-0081 |
| vault:ADR-0036 | ADR-0082 |

Product-scoped vault:ADR-0015 and vault:ADR-0020 stay summarised in ADR-0001 and
move to product repositories.

## Index

| ADR | Title | Status | Refined by |
|---|---|---|---|
| [ADR-0001](ADR-0001-baseline-decisions-from-vault.md) | Baseline decisions from the design vault | accepted | – |
| [ADR-0002](ADR-0002-branch-protection-by-convention-and-merge-train.md) | Branch protection by convention and a merge train | accepted | ADR-0042, ADR-0065, ADR-0077, ADR-0088, ADR-0089 |
| [ADR-0003](ADR-0003-union-merge-for-shared-registers.md) | Union merge for shared registers and a local branch update in the merge train | accepted | ADR-0073 |
| [ADR-0004](ADR-0004-issue-numbered-branches-via-core-extension.md) | Issue-numbered work branches and spec directories through a core Spec Kit extension | accepted | – |
| [ADR-0005](ADR-0005-spec-kit-foundation-preset-extension-bundle.md) | Spec Kit as the foundation – core as preset, extension and bundle | accepted | ADR-0021, ADR-0027, ADR-0087 |
| [ADR-0006](ADR-0006-branching-and-feature-numbering.md) | Branching strategy and feature numbering | accepted | ADR-0019, ADR-0034, ADR-0065 |
| [ADR-0007](ADR-0007-control-plane-documentation-format.md) | Documentation format – ADRs and requirements as in control-plane | accepted | – |
| [ADR-0008](ADR-0008-one-skill-set-for-claude-code-and-copilot.md) | One set of skills and instructions for Claude Code and GitHub Copilot | accepted | ADR-0029, ADR-0086, ADR-0087, ADR-0092 |
| [ADR-0009](ADR-0009-ai-attribution-in-commits-and-pull-requests.md) | AI attribution in commits and pull requests | superseded | – |
| [ADR-0010](ADR-0010-layered-guardrail-enforcement.md) | Layered guardrail enforcement | accepted | ADR-0016, ADR-0030, ADR-0057 |
| [ADR-0011](ADR-0011-product-profile-ui-and-contract-first.md) | Product profile – UI and contract-first for services | superseded | – |
| [ADR-0012](ADR-0012-two-level-grilling-before-specify.md) | Grilling on two levels before specify | accepted | ADR-0019 |
| [ADR-0013](ADR-0013-managed-and-local-customisation-layers.md) | Product customisation layers – managed and local | accepted | ADR-0021 |
| [ADR-0014](ADR-0014-core-installs-its-own-process-from-head.md) | Core installs its own process from the current HEAD | accepted | ADR-0098 |
| [ADR-0015](ADR-0015-ui-skill-set-impeccable-core.md) | UI skill set – Impeccable as the core, ui-ux-pro-max as an option | superseded | ADR-0030 |
| [ADR-0016](ADR-0016-implementation-standards-know-how-and-small-policies.md) | Implementation standards – know-how, small policies and their verification | accepted | ADR-0017, ADR-0020, ADR-0039, ADR-0058 |
| [ADR-0017](ADR-0017-claude-generator-target-domain-rules-and-narrow-always-on.md) | Claude target of the generator – one rules file per domain with `paths` and a narrow always-on set | accepted | ADR-0020, ADR-0029, ADR-0030, ADR-0087 |
| [ADR-0018](ADR-0018-commit-message-check-without-attribution-check.md) | Commit message check in CI without an attribution check | accepted | – |
| [ADR-0019](ADR-0019-lean-path-for-documentation-only-changes.md) | Lean path for documentation-only changes, full Spec Kit path for everything else | accepted | ADR-0030, ADR-0034, ADR-0042, ADR-0064 |
| [ADR-0021](ADR-0021-core-to-product-sync-pushed-from-core-tags.md) | Core-to-product sync – one channel, pushed from core tags | accepted | ADR-0031, ADR-0064 |
| [ADR-0020](ADR-0020-factory-sync-v0-scope-and-dependencies.md) | `factory sync` v0 – scope, dependencies and deferred parts | accepted | ADR-0029 |
| [ADR-0022](ADR-0022-product-file-kinds-and-docs-format-owned-by-skills.md) | Product file kinds – template, managed, authored – and `docs/` formats owned by the writing skill | accepted | ADR-0073 |
| [ADR-0023](ADR-0023-source-materials-as-versioned-evidence-with-a-language-exception.md) | Source materials as versioned evidence in the repository, with a language exception | accepted | – |
| [ADR-0024](ADR-0024-product-repository-structure-conventions.md) | Product repository structure conventions – one directory per stack, one API canon, enforced boundaries | accepted | – |
| [ADR-0025](ADR-0025-product-stages-roadmap-prototype-acceptance-and-derivation.md) | Product stages P0–P3 – rolling-wave roadmap, prototype acceptance, derived data model and contract | accepted | ADR-0038, ADR-0040, ADR-0044 |
| [ADR-0026](ADR-0026-skills-selected-per-repository-profile.md) | Skills selected per repository profile | accepted | ADR-0029, ADR-0031 |
| [ADR-0028](ADR-0028-change-requests-recorded-with-their-own-ids.md) | Change requests recorded in the repository with their own IDs | accepted | – |
| [ADR-0027](ADR-0027-base-preset-product-constitution-and-bundles-installed-from-core.md) | Base preset, product constitution and bundles installed from core | accepted | – |
| [ADR-0029](ADR-0029-tool-neutral-agent-sources-and-the-claude-agents-target.md) | Tool-neutral agent sources and the Claude agents target | accepted | ADR-0030, ADR-0087, ADR-0091 |
| [ADR-0033](ADR-0033-router-as-a-thin-dispatcher-with-state-from-factory-status.md) | Router as a thin dispatcher with state from `factory status` | accepted | ADR-0090, ADR-0099, ADR-0101 |
| [ADR-0034](ADR-0034-bug-triage-and-the-defect-path.md) | Bug triage and the defect path | accepted | ADR-0040, ADR-0079 |
| [ADR-0030](ADR-0030-review-axes-with-a-generic-reviewer-and-a-review-record.md) | Review axes with a generic reviewer and a review record | accepted | ADR-0041, ADR-0058, ADR-0091 |
| [ADR-0031](ADR-0031-design-system-catalogue-owned-by-core.md) | Design system – a UI catalogue owned by core, distributed through one channel with a lock | accepted | ADR-0042, ADR-0064 |
| [ADR-0032](ADR-0032-visual-foundation-base-ui-rhea-geist-dark-mode-and-motion.md) | Visual foundation – Base UI, shadcn style rhea at 13 px, Geist, dark mode and motion tokens | accepted | ADR-0113 |
| [ADR-0035](ADR-0035-ui-routing-with-tanstack-router-behind-catalogue-adapters.md) | UI routing with TanStack Router behind catalogue adapters | accepted | – |
| [ADR-0036](ADR-0036-catalogue-v1-operate-blocks-and-the-ux-standard.md) | Catalogue v1 – Operate blocks and the UX standard | accepted | ADR-0113 |
| [ADR-0037](ADR-0037-ui-review-and-quality-gates.md) | UI review and quality gates – the `ui` axis, visual baselines and community patterns in core's standard | accepted | ADR-0041 |
| [ADR-0038](ADR-0038-data-model-levels-formats-and-generated-ddl.md) | Data model levels – a conceptual domain model, a logical data model and generated DDL | accepted | ADR-0039 |
| [ADR-0039](ADR-0039-data-model-changes-at-any-stage-including-after-production.md) | Data model changes at any stage – announced changes, the logical model as the source of truth and expand/contract after production | accepted | ADR-0093 |
| [ADR-0040](ADR-0040-work-item-types-epic-user-story-bug-and-task.md) | Work item types – epic, user story, bug and task as native GitHub issue types, the current epic as the parent | accepted | ADR-0043 |
| [ADR-0041](ADR-0041-review-rounds-on-the-delta-with-a-stop-rule-a-strict-gate-and-a-review-comment.md) | Review rounds on the delta with a stop rule, a strict gate and a review comment | accepted | ADR-0056, ADR-0058, ADR-0071, ADR-0072, ADR-0076, ADR-0096, ADR-0121 |
| [ADR-0042](ADR-0042-no-sync-exemption-before-product-sync-and-a-bootstrap-push.md) | No `sync/` exemption before product sync, and one bootstrap push | accepted | ADR-0064 |
| [ADR-0043](ADR-0043-issue-types-set-up-per-owner-feature-renamed-to-user-story-and-epic-added.md) | Issue types set up per owner – GitHub's Feature renamed to User Story, Epic added, one fallback | accepted | ADR-0072 |
| [ADR-0044](ADR-0044-core-roadmap-in-the-repository-with-a-one-way-sync-to-the-design-vault.md) | Core roadmap in the repository, synced one way to the design vault, implemented after the pilot passes P2 | accepted | ADR-0076 |
| [ADR-0045](ADR-0045-authentication-and-authorisation-on-oidc-independent-of-the-identity-provider.md) | Authentication and authorisation on OIDC, independent of the identity provider | accepted | – |
| [ADR-0046](ADR-0046-public-core-and-pilot-repositories-with-fictitious-data.md) | Public core and pilot repositories, with fictitious data only in the pilots | accepted | ADR-0057 |
| [ADR-0047](ADR-0047-product-profile-derived-from-stack-packages-stacks-as-building-blocks.md) | Product profile derived from stack packages – stacks as building blocks | accepted | ADR-0075 |
| [ADR-0048](ADR-0048-one-backend-stack-package-in-the-pilot-fastapi-first-node-later.md) | One backend stack package in the pilot – `fastapi` first, `node` later as a package | accepted | – |
| [ADR-0049](ADR-0049-outbound-authentication-to-upstreams-outside-the-identity-provider.md) | Outbound authentication to upstreams – OIDC, and Basic and API key only outbound to systems outside the identity provider | accepted | – |
| [ADR-0050](ADR-0050-contract-bridge-for-code-first-backends-hand-written-code-checked-from-the-canon.md) | Contract bridge for code-first backends – hand-written code, gates measured from the canon | accepted | – |
| [ADR-0051](ADR-0051-decimal-values-in-the-api-contract-as-strings-with-a-pattern.md) | Decimal values in the API contract as strings with a pattern | accepted | – |
| [ADR-0052](ADR-0052-library-skills-absorbed-into-the-stack-skill-upstream-skills-only-as-an-eval-arm.md) | Library skills absorbed into the stack skill – upstream skills only as an eval arm | accepted | – |
| [ADR-0053](ADR-0053-visual-baselines-before-the-review-round-rendered-in-ci-for-the-reviewed-head.md) | Visual baselines before the review round, rendered in CI for the reviewed head | accepted | – |
| [ADR-0054](ADR-0054-deferred-review-findings-shown-by-the-router-and-due-at-the-stage-gate.md) | Deferred review findings shown by the router and due at the stage gate | accepted | – |
| [ADR-0055](ADR-0055-postgresql-as-the-default-product-database.md) | PostgreSQL as the default product database | accepted | – |
| [ADR-0056](ADR-0056-user-visible-defects-at-least-p1-and-narrow-review-rounds-after-the-third.md) | User-visible defects at least P1, and narrow review rounds after the third | accepted | ADR-0071, ADR-0076 |
| [ADR-0057](ADR-0057-secret-leaks-push-protection-before-the-ci-check.md) | Secret leaks – push protection on public repositories ahead of a CI check that cites GR-SEC-001 and GR-SEC-002 | accepted | – |
| [ADR-0058](ADR-0058-guardrail-compliance-cited-in-review-checked-by-id-scoped-per-rule-and-indexed-in-products.md) | Guardrail compliance – cited in review, checked by ID, scoped per rule and indexed in products | accepted | – |
| [ADR-0059](ADR-0059-deferred-findings-gate-at-core-stage-moves.md) | Deferred-findings gate at core's stage moves | accepted | – |
| [ADR-0060](ADR-0060-release-versioning-with-git-cliff-a-release-prep-pull-request-and-notes-in-the-tag-and-the-github-release.md) | Release versioning with git-cliff, a release-prep pull request, and the notes in the tag and the GitHub Release | accepted | ADR-0074, ADR-0076, ADR-0085, ADR-0111 |
| [ADR-0061](ADR-0061-ci-on-github-hosted-runners-while-repositories-are-public-a-self-hosted-runner-for-private-ones-and-ci-that-skips-only-what-a-change-cannot-affect.md) | CI on GitHub-hosted runners while repositories are public, a self-hosted runner for private ones, and CI that skips only what a change cannot affect | accepted | – |
| [ADR-0062](ADR-0062-dashboard-v0-a-core-tool-on-a-dashboard-json-contract-with-a-live-local-mode-a-ci-snapshot-and-a-typed-knowledge-graph.md) | Dashboard v0: a core tool on a `dashboard.json` contract, with a live local mode, a CI snapshot and a typed knowledge graph | accepted | ADR-0084, ADR-0097, ADR-0116, ADR-0117 |
| [ADR-0063](ADR-0063-an-operation-served-from-an-upstream-documents-502-and-504-problems-in-the-api-canon.md) | An operation served from an upstream documents 502 and 504 problems in the API canon | accepted | – |
| [ADR-0064](ADR-0064-a-sync-pull-request-limited-to-the-files-of-the-sync-skips-the-full-path-the-review-record-and-the-catalogue-check.md) | A sync pull request limited to the files of the sync skips the full path, the review record and the catalogue check | accepted | ADR-0073, ADR-0074, ADR-0077, ADR-0112 |
| [ADR-0065](ADR-0065-a-hotfix-reaches-main-through-the-merge-train-after-its-pull-request-into-develop-and-a-pull-request-into-main-gets-no-gate-line.md) | A hotfix reaches main through the merge train after its pull request into develop, and a pull request into main gets no gate line | accepted | ADR-0085 |
| [ADR-0066](ADR-0066-the-release-merge-train-never-updates-develop-and-merges-when-main-adds-nothing-develop-lacks.md) | The release merge train never updates develop and merges when main adds nothing develop lacks | accepted | ADR-0111 |
| [ADR-0067](ADR-0067-core-ships-a-gitleaks-allowlist-limited-to-the-file-digests-of-the-sync-manifest.md) | Core ships a gitleaks allowlist limited to the file digests of the sync manifest | accepted | – |
| [ADR-0068](ADR-0068-one-erwin-compatible-data-model-convention-and-a-generated-model-package-checked-by-data-model-guardrails.md) | One erwin-compatible data model convention and a generated model package, checked by data-model guardrails | accepted | ADR-0074, ADR-0093 |
| [ADR-0069](ADR-0069-the-router-names-pending-decisions-without-a-gate-and-new-ids-come-from-open-pull-requests-too.md) | The router names pending decisions without a gate, and new IDs come from open pull requests too | accepted | ADR-0119 |
| [ADR-0070](ADR-0070-the-merge-train-has-no-check-override-and-an-older-products-first-sync-has-no-supported-path.md) | The merge train has no check override, and an older product's first sync has no supported path | accepted | – |
| [ADR-0071](ADR-0071-scope-creep-graded-by-kind-resolved-base-merges-reviewed-and-technical-rounds-outside-the-round-limit.md) | Scope creep graded by kind, resolved base merges reviewed, and technical rounds outside the round limit | accepted | – |
| [ADR-0072](ADR-0072-bot-texts-without-process-ids-and-an-issue-without-a-type-fails-ci-where-the-owner-has-types.md) | Bot texts without process IDs, and an issue without a type fails CI where the owner has types | accepted | – |
| [ADR-0073](ADR-0073-shared-registers-and-the-roadmap-merge-by-row-id-through-a-git-merge-driver.md) | Shared registers and the roadmap merge by row ID through a git merge driver | accepted | ADR-0120 |
| [ADR-0074](ADR-0074-one-definition-of-a-breaking-change-for-core-and-products-marked-with-a-bang-and-checked-from-the-diff.md) | One definition of a breaking change for core and products, marked with `!` and checked from the diff | accepted | – |
| [ADR-0075](ADR-0075-a-deploy-ready-backend-image-production-server-separate-migration-step-and-readiness.md) | A deploy-ready backend: one managed image, a production server, a separate migration step and readiness | accepted | – |
| [ADR-0077](ADR-0077-a-red-develop-takes-the-sync-pull-request-that-fixes-it.md) | A red develop takes the sync pull request that fixes it | accepted | – |
| [ADR-0076](ADR-0076-the-plan-and-the-records-stay-in-step-with-merged-work-through-pull-request-checks-a-consistency-check-and-the-release-gate.md) | The plan and the records stay in step with merged work through pull request checks, a consistency check and the release gate | accepted | – |
| [ADR-0078](ADR-0078-jira-is-an-overlay-that-mirrors-develop-and-main-written-by-one-deterministic-bot-with-a-platform-account.md) | Jira is an overlay that mirrors develop and main, written by one deterministic bot with a platform account | accepted | ADR-0109, ADR-0110, ADR-0114, ADR-0116 |
| [ADR-0079](ADR-0079-a-jira-intake-is-an-unregistered-ticket-with-the-repository-label-and-every-ticket-the-bot-creates-is-registered-with-its-ref.md) | A Jira intake is an unregistered ticket with the repository label, and every ticket the bot creates is registered with its Ref | accepted | ADR-0083 |
| [ADR-0080](ADR-0080-a-jira-intake-becomes-an-issue-with-the-ticket-text-1-to-1-and-the-session-fetches-attachments-and-comments-into-a-cache.md) | A Jira intake becomes an issue with the ticket text 1:1, and the session fetches attachments and comments into a cache | accepted | ADR-0083, ADR-0109 |
| [ADR-0081](ADR-0081-jira-states-follow-the-repository-done-comes-only-from-the-repository-and-the-bot-corrects-manual-moves-with-a-fuse.md) | Jira states follow the repository: Done comes only from the repository, and the bot corrects manual moves with a fuse | accepted | ADR-0094, ADR-0102, ADR-0109, ADR-0114 |
| [ADR-0082](ADR-0082-work-is-withdrawn-in-the-chat-with-the-agent-and-merged-code-wins-over-a-withdrawal.md) | Work is withdrawn in the chat with the agent, and merged code wins over a withdrawal | accepted | – |
| [ADR-0084](ADR-0084-the-published-dashboard-reads-open-pull-requests-live-in-the-browser-from-the-anonymous-github-api-behind-a-replaceable-source.md) | The published dashboard reads open pull requests live in the browser from the anonymous GitHub API, behind a replaceable source | accepted | – |
| [ADR-0083](ADR-0083-the-platforms-technical-labels-are-intake-wrong-product-and-outside-repo-without-a-prefix-and-the-same-in-jira-and-github.md) | The platform's technical labels are `intake`, `wrong-product` and `outside-repo`, without a prefix and the same in Jira and GitHub | accepted | – |
| [ADR-0085](ADR-0085-a-patch-release-after-a-hotfix-tags-the-hotfix-commit-on-main-with-notes-prepared-in-develop.md) | A patch release after a hotfix tags the hotfix commit on main, with notes prepared in develop | accepted | ADR-0111 |
| [ADR-0086](ADR-0086-vs-code-work-runs-in-the-copilot-harness-and-core-artefacts-use-no-local-only-features.md) | VS Code work runs in the Copilot harness, and core artefacts use no Local-only features | accepted | ADR-0105 |
| [ADR-0087](ADR-0087-a-copilot-target-of-factory-sync-writes-github-skills-instructions-and-agents-and-spec-kit-installs-both-integrations.md) | A `copilot` target of `factory sync` writes `.github` skills, instructions and agents, and Spec Kit installs both integrations | accepted | ADR-0092, ADR-0103, ADR-0104 |
| [ADR-0088](ADR-0088-guards-rest-on-git-ci-and-the-merge-train-and-agent-hooks-from-one-deny-list-are-a-best-effort-layer.md) | Guards rest on git, CI and the merge train, and agent hooks from one deny list are a best-effort layer | accepted | ADR-0105 |
| [ADR-0089](ADR-0089-github-rulesets-protect-main-and-develop-where-the-plan-allows-and-convention-stays-the-fallback.md) | GitHub rulesets protect `main` and `develop` where the plan allows, and convention stays the fallback | accepted | – |
| [ADR-0090](ADR-0090-a-session-starts-from-an-always-on-rule-and-a-brief-state-with-a-start-hook-per-tool-only-as-an-enhancement.md) | A session starts from an always-on rule and a brief state, with a start hook per tool only as an enhancement | accepted | ADR-0099 |
| [ADR-0091](ADR-0091-workers-are-portable-agents-that-may-delegate-and-still-work-without-nested-agents.md) | Workers are portable agents that may delegate, and still work without nested agents | accepted | ADR-0100 |
| [ADR-0092](ADR-0092-spec-kit-renders-extension-skills-for-both-integrations-and-only-installed-paths-are-managed.md) | Spec Kit renders the extension skills for both integrations, and only the paths its install writes are managed | accepted | – |
| [ADR-0093](ADR-0093-database-comments-follow-the-model-through-migrations-and-a-column-holds-a-list-of-data-classes.md) | Database comments follow the model through migrations, and a column holds a list of data classes | accepted | – |
| [ADR-0094](ADR-0094-a-tasks-ticket-waits-for-deployment-when-its-work-shipped-through-a-merged-pull-request-and-an-epic-waits-for-its-items.md) | A Task's ticket waits for deployment when its work shipped through a merged pull request, and an Epic waits for its items | accepted | – |
| [ADR-0095](ADR-0095-the-execution-record-measures-agent-work-through-one-session-source-adapter-per-tool.md) | The execution record measures agent work through one session-source adapter per tool | accepted | – |
| [ADR-0096](ADR-0096-af-pr-writes-a-versioned-execution-record-after-the-review-gate-and-its-commit-keeps-the-round.md) | `af-pr` writes a versioned execution record after the review gate, and its commit keeps the round | accepted | ADR-0106, ADR-0107 |
| [ADR-0099](ADR-0099-a-session-opens-with-an-analysis-and-one-to-three-recommendations-one-guided-interaction-model-holds-everywhere-and-the-human-never-handles-branches.md) | A session opens with an analysis and one to three recommendations, one guided interaction model holds everywhere, and the human never handles branches | accepted | – |
| [ADR-0100](ADR-0100-only-the-lead-talks-to-the-human-every-item-runs-in-a-background-workers-worktree-and-gated-steps-stay-in-the-leads-session.md) | Only the lead talks to the human, every item runs in a background worker's worktree, and gated steps stay in the lead's session | accepted | ADR-0109 |
| [ADR-0101](ADR-0101-a-new-repository-is-set-up-by-a-resumable-wizard-over-a-checked-setup-list-and-a-non-interactive-factory-init.md) | A new repository is set up by a resumable wizard over a checked setup list and a non-interactive `factory init` | accepted | – |
| [ADR-0098](ADR-0098-core-generates-its-own-copies-of-managed-files-listed-in-its-profile.md) | Core generates its own copies of managed files listed in its profile | accepted | – |
| [ADR-0097](ADR-0097-delivery-metrics-are-computed-by-the-dashboard-contract-from-git-github-and-the-review-and-execution-records.md) | Delivery metrics are computed by the dashboard contract from git, GitHub and the review and execution records | accepted | ADR-0106, ADR-0115, ADR-0117 |
| [ADR-0102](ADR-0102-tracker-sync-owns-the-jira-description-which-mirrors-the-issue-body-and-a-persons-edit-becomes-a-comment.md) | tracker-sync owns the Jira description, which mirrors the issue body, and a person's edit becomes a comment | accepted | – |
| [ADR-0103](ADR-0103-the-copilot-target-writes-github-instructions-only-when-the-repository-has-no-claude-target-because-the-copilot-harness-reads-claude-rules.md) | The Copilot target writes `.github/instructions` only when the repository has no Claude target, because the Copilot harness reads `.claude/rules` | accepted | – |
| [ADR-0104](ADR-0104-a-copilot-agent-sets-speckit-python-executable-in-the-same-command-and-vscode-settings-json-serves-only-the-humans-terminal.md) | A Copilot agent sets `SPECKIT_PYTHON_EXECUTABLE` in the same command, and `.vscode/settings.json` serves only the human's terminal | accepted | – |
| [ADR-0105](ADR-0105-under-chathooks-false-no-repository-user-or-folder-plugin-hook-runs-in-the-copilot-harness.md) | Under `ChatHooks = false` no repository, user or folder-plugin hook runs in the Copilot harness | accepted | – |
| [ADR-0106](ADR-0106-the-agent-cost-is-computed-at-read-time-from-a-managed-price-table-as-a-range-at-list-prices.md) | The agent cost is computed at read time from a managed price table, as a range at list prices | accepted | – |
| [ADR-0107](ADR-0107-spec-kit-steps-must-be-invoked-ci-review-record-gates-them-from-the-execution-record-version-2.md) | Spec Kit steps must be invoked: CI `Review record` gates them from the execution record, version 2 | accepted | ADR-0108 |
| [ADR-0109](ADR-0109-a-jira-ticket-is-in-progress-while-its-issue-is-claimed-and-tracker-sync-also-runs-on-issue-and-pull-request-events.md) | A Jira ticket is In Progress while its issue is claimed, and tracker-sync also runs on issue and pull-request events | accepted | ADR-0110, ADR-0114, ADR-0117 |
| [ADR-0108](ADR-0108-copilot-spec-kit-steps-are-measured-and-gated-like-claude-codes.md) | Copilot Spec Kit steps are measured and gated like Claude Code's | accepted | – |
| [ADR-0110](ADR-0110-tracker-sync-runs-that-the-merge-train-counts-only-relay-a-dispatch.md) | tracker-sync runs that the merge train counts only relay a dispatch | accepted | ADR-0112 |
| [ADR-0111](ADR-0111-a-release-whose-merge-conflicts-although-develop-holds-all-of-main-goes-through-a-release-branch.md) | A release whose merge conflicts although develop holds all of main goes through a release branch | accepted | – |
| [ADR-0113](ADR-0113-the-organisation-tokens-carry-one-blue-primary-in-both-modes-and-a-colour-budget.md) | The organisation tokens carry one blue primary in both modes and a colour budget | accepted | – |
| [ADR-0112](ADR-0112-a-sync-pull-request-is-judged-by-the-exemption-helper-of-the-release-it-syncs-to.md) | A sync pull request is judged by the exemption helper of the release it syncs to | accepted | – |
| [ADR-0114](ADR-0114-a-jira-ticket-carries-its-issue-s-assignee-matched-through-the-organisational-e-mail-of-a-people-map-kept-out-of-the-repository.md) | A Jira ticket carries its issue's assignee, matched through the organisational e-mail of a people map kept out of the repository | accepted | ADR-0118 |
| [ADR-0115](ADR-0115-each-delivery-window-carries-its-previous-window-and-each-measure-a-declared-direction.md) | Each delivery window carries its previous window, and each measure a declared direction | proposed | – |
| [ADR-0117](ADR-0117-the-tracker-and-the-dashboard-decide-an-item-s-state-by-one-shared-rule.md) | The tracker and the dashboard decide an item's state by one shared rule | accepted | – |
| [ADR-0118](ADR-0118-the-people-map-is-an-environment-secret-and-a-leftover-variable-is-only-reported.md) | The people map is an Environment secret, and a leftover variable is only reported | accepted | – |
| [ADR-0116](ADR-0116-the-dashboard-reads-the-jira-keys-from-the-bot-s-report-never-from-jira.md) | The dashboard reads the Jira keys from the bot's report, never from Jira | accepted | – |
| [ADR-0121](ADR-0121-the-maintainer-s-status-decisions-are-recorded-by-one-command-whose-mechanical-check-reviews-the-status-pull-request.md) | The maintainer's status decisions are recorded by one command whose mechanical check reviews the status pull request | proposed | – |
| [ADR-0120](ADR-0120-register-cells-that-list-ids-merge-as-the-union-of-the-ids-each-side-added.md) | Register cells that list IDs merge as the union of the IDs each side added | proposed | – |
| [ADR-0119](ADR-0119-new-ids-also-come-from-local-branches-worktrees-and-remote-branches-and-a-clash-is-named.md) | New IDs also come from local branches, worktrees and remote branches, and a clash is named | proposed | – |
