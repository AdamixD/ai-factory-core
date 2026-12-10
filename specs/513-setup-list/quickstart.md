# Quickstart: validate the setup list (#513)

1. Unit tests: `python3 -m unittest discover -s scripts/tests -p 'test_factory_status.py'` – every step's states,
   the marking, the gate, the `next` entry with and without `af-setup`, the brief line, schema 3.
2. Core, online: `python3 scripts/factory_status.py --json | python3 -c 'import json,sys; s=json.load(sys.stdin); print(s["schema"], [(x["id"], x["state"]) for x in s["setup"]])'`
   – expected today: schema 3; `issue-types` done, `sync-list` n/a, `sync-app` done, `actions-policy` n/a,
   `rulesets` n/a, `jira` done, `vscode` n/a; no gate `setup-incomplete`.
3. Offline: the same with `--offline` – GitHub steps `null` with "GitHub was not read: offline"; no gate.
4. Brief: `python3 scripts/factory_status.py --brief` – no `Setup:` line in core today.
5. A product (read-only, from a clone of formula-maker or report-service with this script copied in, or after
   the v0.4.0 sync): no `todo` step, no gate.
6. Dashboard: `npm --prefix dashboard run typecheck && npm --prefix dashboard test`, then
   `python3 scripts/factory_dashboard.py --offline` (or its snapshot command) validates against the contract.
7. CI Init smoke: the state step asserts schema 3 and the offline `setup` shape of a fresh product.
