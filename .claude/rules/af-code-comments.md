---
paths:
  - "**/*.py"
  - "**/*.{ts,tsx}"
---
# Code comments (generated from policies/code-comments – do not edit)

- GR-CMT-001 MUST: Every `TODO` or `FIXME` comment names a GitHub issue: `TODO(#123): …`.
  Incorrect: `# TODO: handle retries` · Correct: `# TODO(#123): handle retries`
- GR-CMT-002 SHOULD: A comment explains why, not what the next line does.
  Incorrect: `i += 1  # increment i` · Correct: `i += 1  # skip the header row`
- GR-CMT-003 MUST: Commented-out code is not committed.
  Incorrect: `# old_total = sum(items)` above live code · Correct: delete it; git keeps history.

Canary: violet-otter-42
