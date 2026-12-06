# Tasks: Golden mutations leave the cheap checks green

**Input**: [spec.md](spec.md), [plan.md](plan.md)

- [x] T001 after each mutation `golden.py run` reruns ruff and lint-imports and expects them green, except ruff for the `sqlmodel` and `HTTPBasic` mutations. (spec FR-001; plan design)
