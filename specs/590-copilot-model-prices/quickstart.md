# Quickstart: validate the Copilot prices (#590)

Prerequisites: Python 3, from the repository root.

1. The price table's own tests (twins, the Copilot fixture priced, the unknown id):
   `python3 -m unittest discover -s scripts/tests -p 'test_model_prices.py'` – all pass.
2. The dashboard's cost tests are unaffected (they use the fixture table):
   `python3 -m unittest discover -s scripts/tests -p 'test_factory_dashboard.py'` – all pass.
3. The whole suite: `python3 -m unittest discover -s scripts/tests -p 'test_*.py'`.
4. By hand: `python3 -c "import json; m=json.load(open('scripts/model_prices.json'))['models']; print(m['claude-opus-5.5']==m['claude-opus-5-5'], 'gpt-6-luna' in m)"`
   prints `True True`.
5. Expected on the dashboard: a pull request with a measured Copilot tool using `claude-opus-5.5` or
   `gpt-6-luna` shows a USD range instead of "unknown"; one with a model the table lacks still shows "unknown"
   and names the model (`data-model.md`, "Effect on the cost").
