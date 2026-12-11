# Contract: the setup list entry `vscode` (state document schema 3)

Consumers: the router (`af-factory`), the wizard (`af-setup`), the dashboard. The schema version stays 3: the
entry keeps its keys, id, actor and place; `state` keeps its type (`"done"`, `"n/a"` or `null`); `todo` never
occurs for this step, so the gate `setup-incomplete` never names it.

```json
{"actor": "human",
 "check": "with the copilot agent, the VS Code approvals mode and allowlist in this machine's user settings",
 "id": "vscode",
 "reason": "the Code user settings lack the runbook's allowlist entry /^git status\\b/",
 "runbook": "docs/runbooks/vscode-copilot.md#2-the-allowlist",
 "state": null}
```

Other shapes: `"state": "done", "reason": null`; `"state": "n/a", "reason": "no VS Code user settings on this
machine"`; `"state": "n/a", "reason": "the profile's agents do not include copilot"`; the reasons of
`data-model.md`.

Behaviour:
- offline and online alike (no `gh` call for this step);
- reads only the files of research R1; never writes them; never fails the document;
- `--brief` shows nothing new (no gate).
