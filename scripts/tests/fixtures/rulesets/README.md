# Recorded rulesets answers (spec 467)

GitHub REST answers for `scripts/tests/test_setup_rulesets.py`, in the shape of
https://docs.github.com/en/rest/repos/rules (read 2026-12-10): a ruleset as `GET repos/<r>/rulesets/<id>`
returns it after `scripts/setup_rulesets.py` created it for a repository whose workflows report the checks
`Lint` and `Test` (GitHub adds `id`, `source`, `node_id`, `_links`, the dates and parameter defaults), the list
entry of `GET repos/<r>/rulesets`, and the error lines `gh api` prints. No token or real repository data.
