# Tech – ai-factory-core

| Area | Choice | Notes |
|---|---|---|
| Process foundation | [github/spec-kit](https://github.com/github/spec-kit) v1.4.5, commit `6ba8bee` | pinned in `.factory/speckit.lock.json`; no fork |
| Spec Kit runner | `uv` / `uvx` | `uvx --from git+https://github.com/github/spec-kit.git@<commit> specify …` |
| Agents | Claude Code, GitHub Copilot (VS Code, cloud agent) | one source of skills, generated for both (F1.5) |
| Spec Kit integrations | `claude` (installed); `copilot` (PoC F1.2) | |
| Scripts and CI checks | Python 3.11+ standard library | `scripts/ci/` |
| CI | GitHub Actions | actions pinned by commit SHA |
| Tracker | GitHub Issues | branch names use issue numbers |
| Products' target platform | Azure | relevant to stack packages, not to core itself |

## Pinned versions and upgrades
- Spec Kit: exact pin (version, tag, commit) plus the drift test
  `scripts/ci/check_speckit_drift.py`. An upgrade is a pull request that reinstalls
  Spec Kit at the new commit, updates the lock, and passes the drift test.
- GitHub Actions: pinned by commit SHA with the version in a comment.

## Local setup
```bash
brew install uv            # or: pipx install uv
python3 scripts/ci/check_doc_ids.py
python3 scripts/ci/check_speckit_drift.py            # needs network
python3 scripts/ci/check_speckit_drift.py --offline  # version + integrity only
```
