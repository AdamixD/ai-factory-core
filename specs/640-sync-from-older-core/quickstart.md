# Quickstart: validate #640

## 1. Unit and workflow tests

```bash
(cd scripts/tests && python3 -m unittest test_core_sync_job test_tracker_sync_workflow test_sync_exemption)
uv run generator/factory_sync.py --check
```

Expected: pass; the four steps carry the same helper-source block; the relay test without the bot passes.

## 2. Replay on the real sync pull requests (read-only, nothing pushed)

For each of `AdamixD/ai-factory-report-service#64` and `AdamixD/ai-factory-formula-maker#106`, in a scratch clone:

```bash
git clone --quiet https://github.com/AdamixD/<product>.git p && cd p
git fetch --quiet origin "pull/<pr>/head:pr" develop
base="$(git merge-base origin/develop pr)"
git show "$base:scripts/ci/sync_exemption.py" > /tmp/base_helper.py
python3 -I /tmp/base_helper.py --base origin/develop --head pr --head-branch sync/<N>-core-v0.4.0   # exempt=false
curl -fsSL https://raw.githubusercontent.com/AdamixD/ai-factory-core/refs/tags/v0.4.0/scripts/ci/sync_exemption.py > /tmp/tag_helper.py
python3 -I /tmp/tag_helper.py --base origin/develop --head pr --head-branch sync/<N>-core-v0.4.0    # exempt=true
```

Then run the helper-source block itself (extracted from `stacks/common/managed/ci.yml`) in the clone with
`HEAD_REF=sync/<N>-core-v0.4.0` and check that it places the tag's helper and logs `ai-factory-core v0.4.0`.

## 3. Relay

Run the relay step in a directory without `scripts/tracker_sync.py`: exit 0, the notice, no `gh` call.
