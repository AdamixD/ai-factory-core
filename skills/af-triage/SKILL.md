---
name: af-triage
description: "Triage a bug report: reproduce it, decide whether a requirement is violated (a defect for the fix path) or missing (a requirements change), and hand over. Use when something does not work, is broken, gives a wrong result or a test fails."
---

# af-triage

A bug is either a **defect** – the code violates an FR – or a **requirements
change** – no FR covers the behaviour, or the FR itself is what the reporter
rejects (FR-21, ADR-0034). Triage decides which, with evidence, before any code
changes. A defect takes the full path with a short defect spec and a regression
test that is **red** before the fix; NFR-08 applies as to any change.

## Steps

1. **Ground.** Run `python3 scripts/factory_status.py --json --offline` for the
   profile and the branch. Read the report, the FR rows it touches in
   `docs/requirements/requirements.md` (and their ADRs and `SRC-NN@vN` sources),
   and the code or document that produces the behaviour. Done when you can name
   the candidate FR rows and their status, or say that none applies.
2. **Reproduce.** Make the behaviour observable: a command or a test that shows
   it, or – when nothing in the repository runs it – the exact line of code or
   configuration that produces it (`file:line`, with the value). Done when you
   hold the evidence. Without evidence after reasonable attempts, stop: ask for
   the missing information ([references/defect-spec.md](references/defect-spec.md),
   "Not reproduced") and create nothing.
3. **Classify.**
   - **Defect**: an FR that is not `deprecated` requires different behaviour than
     the evidence shows. Name the FR and quote its acceptance criterion.
   - **Requirements change**: no FR covers the behaviour, or the behaviour follows
     an FR the reporter disagrees with. A request for new behaviour framed as a
     bug belongs here.
   Done when the class is backed by the FR text or by the absence of one. When
   two FR rows conflict, say so: that is a requirements change.
4. **Choose the branch** (defect only): `fix/` from `develop`; `hotfix/` from
   `main` only when the defect is on `main` and the maintainer wants it fixed in
   production (two pull requests, ADR-0006). Ask when the report does not say.
5. **Hand over** in the user's language:
   - defect: the grounded input for `/speckit-specify` from
     [references/defect-spec.md](references/defect-spec.md), filled in; the first
     task writes the regression test and sees it fail;
   - requirements change: the hand-over in the same reference, routed to
     `af-grilling` and `af-requirements` (and `af-roadmap` in a product).
   The issue: propose its title and body and create it with
   `gh issue create` only on the maintainer's yes; a branch comes later from the
   `speckit-specify` hook. Done when the maintainer has the class, the evidence
   and the next skill.

## Gotchas

- Triage changes no code and no test file: the fix starts after specify, with
  the red regression test as its first task.
- A defect in a feature that is still on its branch is fixed on that branch
  (the feature's own tasks), not through a new `fix/` branch.
