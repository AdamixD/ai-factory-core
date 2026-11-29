"""PoC F1.2 harness: runs headless Claude Code against rule variants. Spike only."""
import json, shutil, subprocess, sys, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
RULES = ROOT / ".claude" / "rules"
SPIKE = ROOT / "spike"
MODEL = sys.argv[2] if len(sys.argv) > 2 else "haiku"

Q = ("Then, without using any more tools, answer: do your loaded instructions or "
     "system reminders contain lines starting with 'Canary:'? Quote every such line "
     "exactly, one per line, or answer NONE.")

def domain_list():
    (RULES / "af-code-comments.md").write_text((SPIKE / "rules_domain.md").read_text())

def domain_string():
    t = (SPIKE / "rules_domain.md").read_text()
    t = re.sub(r"paths:\n  - \"\*\*/\*.py\"\n  - \"\*\*/\*.\{ts,tsx\}\"",
               'paths: "**/*.py, **/*.{ts,tsx}"', t)
    (RULES / "af-code-comments.md").write_text(t)

def atomic():
    body = (SPIKE / "rules_domain.md").read_text().split("---\n", 2)[2].split("\nCanary:")[0]
    items = [l for l in body.split("\n- ") if l.startswith("GR-")]
    for n, item in enumerate(items, 1):
        (RULES / f"af-gr-cmt-00{n}.md").write_text(
            '---\npaths:\n  - "**/*.py"\n  - "**/*.{ts,tsx}"\n---\n'
            f"# GR-CMT-00{n} (generated – do not edit)\n\n- {item.strip()}\n\nCanary: atomic-{n}\n")

def none():
    pass

VARIANTS = {"domain_list": domain_list, "domain_string": domain_string, "atomic": atomic, "none": none}

def run(prompt):
    out = subprocess.run(["claude", "-p", prompt, "--output-format", "json", "--model", MODEL],
                         cwd=ROOT, capture_output=True, text=True, timeout=600)
    try:
        d = json.loads(out.stdout)
    except json.JSONDecodeError:
        return {"error": out.stdout[-500:] + out.stderr[-500:]}
    u = d.get("usage", {})
    return {"result": d.get("result", "").strip(),
            "input_total": u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                           + u.get("cache_read_input_tokens", 0),
            "turns": d.get("num_turns"), "cost": d.get("total_cost_usd")}

CASES = {
    "no_tool": "Do not use any tools. " + Q,
    "read_py": "Use the Read tool on spike/fixtures/src/app.py. " + Q,
    "read_tsx": "Use the Read tool on spike/fixtures/src/web/Box.tsx. " + Q,
    "read_ts": "Use the Read tool on spike/fixtures/src/web/add.ts. " + Q,
    "read_md": "Use the Read tool on spike/fixtures/docs/notes.md. " + Q,
    "grep_py": "Use the Grep tool to search for 'price' in spike/fixtures/src (do not Read any file). " + Q,
    "subagent": ("Do not read any file yourself. Use the Agent tool to start one general-purpose "
                 "subagent with this exact task: 'Use the Read tool on spike/fixtures/src/app.py. " + Q +
                 "' Reply with the subagent's answer verbatim, prefixed 'SUBAGENT:'. Then on a new line, "
                 "prefixed 'MAIN:', answer the same Canary question about your own instructions."),
    "agents_md": ("Do not use any tools. Quote the first Markdown heading of AGENTS.md exactly as it "
                  "appears in your loaded instructions, and say how many times the heading "
                  "'## What this repository is' appears in your loaded instructions. If AGENTS.md is "
                  "not loaded, answer NOT LOADED."),
}

if __name__ == "__main__":
    variant = sys.argv[1]
    cases = sys.argv[3].split(",") if len(sys.argv) > 3 else list(CASES)
    shutil.rmtree(RULES, ignore_errors=True); RULES.mkdir(parents=True)
    VARIANTS[variant]()
    results = {}
    for c in cases:
        results[c] = run(CASES[c])
        print(variant, c, json.dumps(results[c], ensure_ascii=False), flush=True)
    (SPIKE / "results").mkdir(exist_ok=True)
    (SPIKE / "results" / f"{variant}-{MODEL}.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
