# Data model: the catch-up of ended requirements (#641)

No stored data changes. The catch-up reads and writes these existing records:

| Record | Where | Read | Written |
|---|---|---|---|
| Requirement row | `docs/requirements/requirements.md` | ID, status | status `accepted` → `implemented` (only rows with complete evidence) |
| Roadmap item | `docs/roadmap.md` | ID, FR, state, issue | never |
| Merged pull request | GitHub (`gh pr list --state merged --base develop`) | number, title, head, merge | never |
| Spec directory | `specs/<issue>-<slug>/` on `develop` | exists, cites the row | never |

## A row's outcome

| Row status | Items citing it | Evidence | Outcome |
|---|---|---|---|
| `accepted` | all `done`/`dropped`, ≥ 1 `done` | a merged pull request for every `done` item | `implemented`, listed in the description |
| `accepted` | all `done`/`dropped`, ≥ 1 `done` | a `done` item without one | stays `accepted`; the gap is reported (the guard stays red) |
| `accepted` | an item not ended | – | not a catch-up row (the guard does not name it) |
| `proposed` | any | – | untouched; the maintainer decides |
