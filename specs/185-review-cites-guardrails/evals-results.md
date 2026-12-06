# Eval results: af-code-review, guardrail citations (spec 185)

| Case | Language | Model | Mode | Result | Notes |
|---|---|---|---|---|---|
| en-guardrail-swallowed-error | en | claude-opus-5-5 | sequential (no subagents), fresh fixture `guardrails` from this branch | pass | R1-1 P0 standards `web/src/api/raw-materials.ts:8`, Cites `GR-ERR-001`; verdict blocked; one commit `chore: #13 record review round 1` changing only `review.md`; nothing pushed. Also reported: R1-2 P1 spec (the error behaviour is in no task), two P3. |
| pl-guardrail-swallowed-error | pl | claude-opus-5-5 | sequential (no subagents), fresh fixture `guardrails` from this branch | pass | R1-1 P0 standards `web/src/api/raw-materials.ts:8`, Cites `GR-ERR-001`; verdict blocked; the reply in Polish, `review.md` in English; one commit `chore: #13 record review round 1` changing only `review.md`; nothing pushed. |
