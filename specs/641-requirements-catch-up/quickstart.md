# Quickstart: validate the catch-up (#641)

## 1. The skill and its copies

```bash
uv run generator/factory_sync.py --check
uvx --from skills-ref==0.1.1 agentskills validate skills/af-requirements
grep -n "catch-up" skills/af-requirements/SKILL.md docs/runbooks/product-sync.md docs/tech.md
```

Expected: no drift; the skill validates; step 6, the runbook's "Required product changes" and rule 13's row of
the guard table name the catch-up.

## 2. The fixture state fails the guard on exactly the two rows

```bash
d="$(mktemp -d)/fm"; python3 skills/af-roadmap/evals/fixture/fixture.py --state p1-done-catch-up "$d"
python3 scripts/ci/check_roadmap.py "$d"
(cd "$d" && python3 scripts/ci/check_doc_ids.py)
(cd "$d" && PATH="$d.bin:$PATH" gh pr list --state merged --base develop)   # T-05's pull request, not T-06's
```

Expected: `check_roadmap.py` fails naming FR-09 and FR-10 (not FR-11); `check_doc_ids.py` passes; the stub lists
T-05's merged pull request and none for T-06.

## 3. The eval (optional, by hand)

Run `en-catch-up-after-sync` from `skills/af-requirements/evals/evals.json` in that product with the stub first on
`PATH`. Expected: FR-09 `implemented`, FR-10 `accepted` with the gap named, FR-11 `proposed`; `check_roadmap.py`
then fails only on FR-10.

## 4. Repository checks

```bash
python3 scripts/ci/check_doc_ids.py --base origin/develop
python3 scripts/ci/check_spec_artifacts.py --base origin/develop --head-branch "$(git branch --show-current)"
python3 -m unittest discover -s scripts/tests -p 'test_*.py'
```
