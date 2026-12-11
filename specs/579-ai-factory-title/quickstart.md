# Quickstart: check "AI Factory" and the repository line (#579)

Prerequisites: Node 26, `npm --prefix dashboard ci`.

1. Unit tests and checks (the new `src/app/Shell.test.tsx` among them):

   ```bash
   npm --prefix dashboard run lint && npm --prefix dashboard run typecheck && npm --prefix dashboard test && npm --prefix dashboard run build
   ```

   Expected: green; `Shell.test.tsx` covers the cases of [contracts/shell.md](contracts/shell.md).

2. The local dashboard on this repository:

   ```bash
   python3 scripts/factory_dashboard.py
   ```

   Open http://127.0.0.1:8765/. Expected: the sidebar reads "AI Factory" over "Local mode"; every
   page shows `AdamixD/ai-factory-core · <branch> @ <sha> · Updated <time>` under its header, the
   name opening GitHub in a new tab; the header bar has no "Updated" text; the tab reads
   "Overview · AI Factory · ai-factory-core". Narrow the window to 375 px: the line wraps.

3. End-to-end (axe and the 375 px overflow check; baselines compare only in the pinned container):

   ```bash
   npm --prefix dashboard run e2e
   ```

   Expected: `e2e/shell.spec.ts` passes on every routed page. In CI the visual comparison fails on
   every baseline (the shell changed): check a sample of each page in the run's diff, then
   `npm --prefix dashboard run e2e:accept -- <run id>` (`docs/runbooks/visual-baselines.md`).
