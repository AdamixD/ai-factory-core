---
domain: code-comments
scope: org
version: 0.1.0
---
# Policy: code comments

### GR-CMT-001
**MUST** – Every `TODO` or `FIXME` comment names a GitHub issue: `TODO(#123): …`.

```python
# Incorrect
# TODO: handle retries
# Correct
# TODO(#123): handle retries
```
Rationale: an untracked TODO is never done; the issue number makes it searchable and closable.

### GR-CMT-002
**SHOULD** – A comment explains why, not what the next line does.

```python
# Incorrect
i += 1  # increment i
# Correct
i += 1  # skip the header row
```
Rationale: "what" comments drift from the code and add noise.

### GR-CMT-003
**MUST** – Commented-out code is not committed.

```python
# Incorrect
# old_total = sum(items)
total = sum(i.price for i in items)
# Correct
total = sum(i.price for i in items)
```
Rationale: version control keeps history; dead code misleads readers and agents.
