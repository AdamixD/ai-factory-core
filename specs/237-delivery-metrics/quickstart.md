# Quickstart: delivery metrics (spec 237)

```bash
python3 scripts/factory_dashboard.py --json | python3 -c 'import json,sys; d=json.load(sys.stdin)["delivery"]; print(d["sources"]); print([w["id"] for w in d["windows"]])'
python3 -m unittest discover -s scripts/tests -p 'test_factory_dashboard.py'
npm --prefix dashboard run build && python3 scripts/factory_dashboard.py   # then open http://127.0.0.1:8765/#/delivery
```

- Delivery: switch the window; every tile shows its sample size; without GitHub the GitHub-based tiles say
  "unavailable" with the reason.
- `#/delivery/execution?pr=502`: the card of US-20's pull request – its record gives the step durations and usage.
- `#/delivery/execution?item=US-20`: the cards of the item's pull requests.
