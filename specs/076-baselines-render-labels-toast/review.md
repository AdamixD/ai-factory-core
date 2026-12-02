# Review record: 076-baselines-render-labels-toast

## Round 1 – 2026-12-02 – `7afa48b`

Axes: spec, standards, ui

Reviewers: subagent, claude-opus-5-5

| ID | Severity | Axis | Location | Cites | Finding | Status |
|---|---|---|---|---|---|---|
| R1-1 | P3 | spec | specs/076-baselines-render-labels-toast/plan.md:30 | – | The plan says to click the toast's "Close toast" button, but the test closes it through `[data-slot="toast-close"]` because Base UI renders the button `aria-hidden`; the plan was not updated. | open |
| R1-2 | P3 | standards | stacks/react/template/e2e/state.ts:160 | – | The comment "The viewport, as the user sees it" and the JSDoc "compare a screenshot of the viewport" do not cover the `region` case. | open |

Verdict: pass with remarks
