"""Replace the literal motion values of shadcn/ui components with the motion tokens.

Run after copying components from the pinned shadcn CLI into `ui/` (README.md, step 4).
Idempotent: a second run changes nothing. `--check` exits 1 when a file would change or
when a literal duration or easing is left (core generator tests run the same check).

Usage: python3 stacks/react/catalogue/postprocess.py [--check]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

UI = Path(__file__).resolve().parent / "ui"

# (file, literal, token) – the token utilities come from the generated tokens.css:
# duration-instant (state changes), duration-fast (popovers, menus, tooltips),
# duration-surface (dialogs, toasts); ease-standard, ease-enter, ease-exit.
REPLACEMENTS: list[tuple[str, str, str]] = [
    ("dialog.tsx", "duration-100", "duration-surface"),
    ("dropdown-menu.tsx", "duration-100", "duration-fast"),
    ("select.tsx", "duration-100", "duration-fast"),
    ("select.tsx", "duration-200", "duration-instant"),
    ("input.tsx", "duration-200", "duration-instant"),
    ("textarea.tsx", "duration-200", "duration-instant"),
    ("toast.tsx", "duration-250 ease-[cubic-bezier(0.22,1,0.36,1)]", "duration-surface ease-enter"),
    (
        "toast.tsx",
        "[transition:transform_500ms_cubic-bezier(0.22,1,0.36,1),opacity_500ms,height_150ms]",
        "[transition:transform_var(--motion-duration-surface)_var(--ease-enter),"
        "opacity_var(--motion-duration-surface)_var(--ease-enter),"
        "height_var(--motion-duration-fast)_var(--ease-standard)]",
    ),
]

# Literal motion values that must not stay in the catalogue.
LITERAL = re.compile(r"\bduration-\d+\b|\bease-\[|\d+m?s_|cubic-bezier\(")


def process(check: bool) -> list[str]:
    problems: list[str] = []
    for name in sorted({file for file, _, _ in REPLACEMENTS}):
        path = UI / name
        text = path.read_text(encoding="utf-8")
        new = text
        for file, literal, token in REPLACEMENTS:
            if file == name:
                new = new.replace(literal, token)
        if new != text:
            if check:
                problems.append(f"{path.name}: literal motion values; run postprocess.py")
            else:
                path.write_text(new, encoding="utf-8")
    for path in sorted(UI.glob("*.tsx")):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in LITERAL.finditer(line):
                problems.append(f"{path.name}:{number}: literal motion value {match.group(0)!r}; use a motion token")
    return problems


if __name__ == "__main__":
    found = process(check="--check" in sys.argv[1:])
    for problem in found:
        print(problem, file=sys.stderr)
    sys.exit(1 if found else 0)
