---
domain: secrets
scope: org
applies-to: always
version: 0.1.0
---
# Policy: secrets

Always on: an agent creates config, tests and scripts and runs commands without reading a matching file first, so a path-scoped rule would load too late to prevent a leak.

### GR-SEC-001
**MUST** – Secret values are never committed, in code, config, tests or docs; code reads them from environment variables or a secret store.

```python
# Incorrect
PAYMENT_API_KEY = "sk_live_<real-key>"
# Correct
PAYMENT_API_KEY = os.environ["PAYMENT_API_KEY"]
```
Rationale: git history is permanent and copied to every clone; a committed secret counts as leaked.

### GR-SEC-002
**MUST** – Only `.env.example` with placeholder values is committed; every other `.env` file stays git-ignored.

```text
# Incorrect (tracked files)
.env
.env.local
# Correct (tracked files)
.env.example   # PAYMENT_API_KEY=<set-me>
```
Rationale: `.env` files hold real values by design; the example file documents the names without them.

### GR-SEC-003
**SHOULD** – A secret that reached a commit, log, ticket or chat is reported to its owner for revocation and rotation.

```text
# Incorrect
Removed the key from the last commit; done.
# Correct
The key was pushed in a1b2c3d; revoke and rotate PAYMENT_API_KEY before anything else.
```
Rationale: rewriting history does not reach clones, forks, CI logs or caches; only rotation makes the old value useless.

### GR-SEC-004
**SHOULD** – Commands and tool output show secret names and presence, not values.

```bash
# Incorrect
echo "$PAYMENT_API_KEY"
# Correct
test -n "$PAYMENT_API_KEY" && echo "PAYMENT_API_KEY is set"
```
Rationale: terminal and agent transcripts are stored and shared like logs.
