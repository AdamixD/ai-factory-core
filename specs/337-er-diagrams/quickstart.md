# Quickstart: validate the ER diagrams (US-30)

From the repository root, on `feat/337-er-diagrams`.

1. Unit tests (every GR-DATA-019 finding, placement file, determinism, views):

   ```bash
   python3 -m unittest scripts/tests/test_data_model_diagram.py
   ```

2. The fixture's expected diagrams are current and pass the lint (GR-DATA-019):

   ```bash
   python3 scripts/data_model_diagram.py --check \
     --model-json "scripts/tests/fixtures/data-model/service-order/expected/data-model/model.json" \
     --out-dir "scripts/tests/fixtures/data-model/service-order/expected/diagrams"
   ```

   Expected: exit 0; crossing warnings on both diagrams are expected (WARN, explained in the pull request).

3. Generate the format example's package and diagrams in a scratch directory:

   ```bash
   d="$(mktemp -d)"
   # extract the rental-desk example as the core CI job does, then:
   python3 scripts/data_model_package.py --model "$d/data-model.md" --out-dir "$d/pkg" --schema "$d/schema.sql"
   python3 scripts/data_model_diagram.py --model-json "$d/pkg/model.json"
   python3 scripts/data_model_diagram.py --model-json "$d/pkg/model.json" --check
   ```

4. Placement round trip:

   ```bash
   python3 scripts/data_model_diagram.py --model-json "$d/pkg/model.json" --layout "$d/layout.json" --write-layout
   python3 scripts/data_model_diagram.py --model-json "$d/pkg/model.json" --layout "$d/layout.json" --check
   ```

   Expected: exit 0 – the written placement reproduces the automatic diagrams.

5. Visual check (GR-DATA-020): open both SVGs in a browser next to the reference examples;
   names inside their boxes, related tables adjacent, every line traceable, the notation of
   [contracts/svg.md](contracts/svg.md).

6. Timing (SC-003): `time python3 scripts/data_model_diagram.py --model-json …` on the fixture:
   under 3 s locally.
