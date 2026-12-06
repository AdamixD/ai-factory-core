# Tasks: Must coverage lists files without git quirks

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 `check_must_coverage.py` lists files with `git ls-files -z` (NUL split), checks `.git` before calling git and falls back to every file when the git binary is missing. (spec FR-001; plan design)
