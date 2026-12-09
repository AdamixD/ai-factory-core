# Review record: 416-jira-profile-keys

## Round 1 – 2026-12-09 – `711150a`

Axes: spec, standards

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P3 | spec | specs/416-jira-profile-keys/tasks.md:13 | – | Tasks T001–T010 are delivered by the range but still unticked, so the record reads as if nothing was implemented. | open |
| R1-2 | P3 | standards | specs/416-jira-profile-keys/plan.md:56 | – | The plan and tasks.md name the helper `label_errors(label)`; the code defines `label_error`, which returns one message or None. | open |
| R1-3 | P3 | standards | generator/tests/test_profile_tracker.py:171 | – | `TemplateProfile` fills the template's placeholders with its own `str.replace` chain instead of `factory.init.render_profile`, although it says the profile is rendered as `factory init` renders it; the copy can drift. | open |

Verdict: pass with remarks
