"""Adapt the shadcn/ui components copied from the pinned CLI to the organisation catalogue.

Run after copying components from the pinned shadcn CLI into `ui/` (README.md, step 4). In order:

1. apply the patches in `patches/` (`<file>.patch`, unified diffs against the CLI output),
   which make dialogs, alert dialogs and sheets animate with `motion` (ADR-0036), give the
   sidebar and the toast their accessible names from `labels.tsx` (the product's locale) and
   animate the sidebar rail without `transition-all`;
2. replace literal durations and easings with the motion tokens, type sizes outside the
   organisation scale with the nearest step, and `transition-all` with `transition` (lint
   forbids animating every property, spec 061 FR-009);
3. rewrite the import of the `use-mobile` hook to `@/components/ui/use-mobile` (the CLI writes
   the hook to `src/hooks/`, which the catalogue does not own; README step 4 copies it into
   `ui/`), and report any other import from `@/hooks/`;
4. remove an `import * as React` the file does not use (`tsc -b` fails under `noUnusedLocals`).

Idempotent: a second run changes nothing. `--check` exits 1 when a file would change, a patch
is not applied, or a literal duration or easing is left (core generator tests run the same check).

Usage: python3 stacks/react/catalogue/postprocess.py [--check]
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
UI = ROOT / "ui"
PATCHES = ROOT / "patches"

# (file, literal, token) – the token utilities come from the generated tokens.css:
# duration-instant (state changes), duration-fast (popovers, menus, tooltips),
# duration-surface (surfaces); ease-standard, ease-enter, ease-exit; the CSS springs
# duration-spring-surface with ease-spring-surface (toast, sidebar width).
REPLACEMENTS: list[tuple[str, str, str]] = [
    ("dropdown-menu.tsx", "duration-100", "duration-fast"),
    ("popover.tsx", "duration-100", "duration-fast"),
    ("select.tsx", "duration-100", "duration-fast"),
    ("select.tsx", "duration-200", "duration-instant"),
    ("input.tsx", "duration-200", "duration-instant"),
    ("input-group.tsx", "duration-200", "duration-instant"),
    ("textarea.tsx", "duration-200", "duration-instant"),
    ("sidebar.tsx", "duration-200 ease-linear", "duration-spring-surface ease-spring-surface"),
    (
        "sidebar.tsx",
        "transition-[width,height,padding] duration-200",
        "transition-[width,height,padding] duration-spring-surface ease-spring-surface",
    ),
    ("sidebar.tsx", '"@/hooks/use-mobile"', '"@/components/ui/use-mobile"'),
    # animate the usual properties, not every property (anti-slop lint, spec 061 FR-009)
    ("badge.tsx", "whitespace-nowrap transition-all focus-visible", "whitespace-nowrap transition focus-visible"),
    ("button.tsx", "whitespace-nowrap transition-all outline-none", "whitespace-nowrap transition outline-none"),
    ("switch.tsx", "border-2 transition-all outline-none", "border-2 transition outline-none"),
    ("tabs.tsx", "text-foreground/60 transition-all", "text-foreground/60 transition"),
    # a progress bar is information, not where the user is: a grey indicator (colour budget, ADR-0113), and its width
    # is not animated (E8 animates only transform and opacity; spec 643 review R1-1)
    ("progress.tsx", "h-full bg-primary transition-all", "h-full bg-muted-foreground"),
    # the chart's colours come only from the tokens (lint forbids colour literals, spec 643): the grid,
    # reference lines, dots and sectors take the token classes whatever stroke recharts gives them
    ("chart.tsx", "[&_.recharts-cartesian-grid_line[stroke='#ccc']]", "[&_.recharts-cartesian-grid_line]"),
    ("chart.tsx", "[&_.recharts-dot[stroke='#fff']]", "[&_.recharts-dot]"),
    ("chart.tsx", "[&_.recharts-polar-grid_[stroke='#ccc']]", "[&_.recharts-polar-grid_*]"),
    ("chart.tsx", "[&_.recharts-reference-line_[stroke='#ccc']]", "[&_.recharts-reference-line_line]"),
    ("chart.tsx", "[&_.recharts-sector[stroke='#fff']]", "[&_.recharts-sector]"),
    # the primary blue is a fill only, never a text colour: links take the text colour (#642;
    # the blue is 2.90:1 on the dark background)
    ("button.tsx", 'link: "text-primary underline-offset-4', 'link: "text-foreground underline-offset-4'),
    ("badge.tsx", 'link: "text-primary underline-offset-4', 'link: "text-foreground underline-offset-4'),
    ("empty.tsx", "[&>a:hover]:text-primary", "[&>a:hover]:text-foreground"),
    ("field.tsx", "[&>a:hover]:text-primary", "[&>a:hover]:text-foreground"),
    # a fixed skeleton width: a random one makes every screenshot different (spec 061)
    ("sidebar.tsx", "Math.floor(Math.random() * 40) + 50", "70"),
    ("sidebar.tsx", "// Random width between 50 to 90%.", "// A fixed width, so screenshots are stable (ai-factory-core spec 061)."),
    ("toast.tsx", "duration-250 ease-[cubic-bezier(0.22,1,0.36,1)]", "duration-surface ease-enter"),
    # titles: the organisation type scale has no `lg` (DESIGN.md); titles use `base` as in dialog.tsx
    ("alert-dialog.tsx", "font-heading text-lg", "font-heading text-base"),
    ("empty.tsx", "font-heading text-lg", "font-heading text-base"),
    (
        "toast.tsx",
        "[transition:transform_500ms_cubic-bezier(0.22,1,0.36,1),opacity_500ms,height_150ms]",
        "[transition:transform_var(--motion-duration-spring-surface)_var(--ease-spring-surface),"
        "opacity_var(--motion-duration-surface)_var(--ease-enter),"
        "height_var(--motion-duration-fast)_var(--ease-standard)]",
    ),
]

# Literal motion values that must not stay in the catalogue.
LITERAL = re.compile(r"\bduration-\d+\b|\bease-\[|\d+m?s_|cubic-bezier\(")
REACT_IMPORT = 'import * as React from "react"\n'
HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


class PatchError(Exception):
    pass


Hunk = tuple[int, int, list[str]]  # start line in the old file, in the new file (1-based), lines
WINDOW = 20  # how far from its stated line a hunk may be found (the CLI output moves a little)


def parse_patch(text: str) -> tuple[str, list[Hunk]]:
    """The target file name (`ui/<file>`) and the hunks of a unified diff of one file."""
    lines = text.splitlines(keepends=True)
    target = ""
    hunks: list[Hunk] = []
    for line in lines:
        if line.startswith("+++ "):
            target = line[4:].strip().split("\t")[0].removeprefix("b/")
        elif match := HUNK.match(line):
            hunks.append((int(match.group(1)), int(match.group(3)), []))
        elif hunks and line[:1] in (" ", "+", "-"):
            hunks[-1][2].append(line)
        elif hunks and line.startswith("\\"):
            continue  # "\ No newline at end of file"
    if not target.startswith("ui/") or not hunks:
        raise PatchError("not a unified diff of one file under ui/")
    return target, hunks


def apply_hunks(text: str, hunks: list[Hunk], reverse: bool = False) -> str:
    """Apply (or revert) hunks exactly: every context and removed line must match, at the line
    the hunk states or within `WINDOW` lines of it (the nearest match wins)."""
    lines = text.splitlines(keepends=True)
    out: list[str] = []
    position = 0
    for old_start, new_start, hunk in hunks:
        old = [line[1:] for line in hunk if line[0] in (" ", "+" if reverse else "-")]
        new = [line[1:] for line in hunk if line[0] in (" ", "-" if reverse else "+")]
        if not any(line[0] == " " for line in hunk):
            raise PatchError("a hunk has no context lines")
        stated = (new_start if reverse else old_start) - 1  # a line of `text`, the input
        candidates = [
            start
            for start in range(max(position, stated - WINDOW), min(len(lines) - len(old), stated + WINDOW) + 1)
            if lines[start : start + len(old)] == old
        ]
        if not candidates:
            raise PatchError("a hunk does not match")
        start = min(candidates, key=lambda c: abs(c - stated))
        out.extend(lines[position:start])
        out.extend(new)
        position = start + len(old)
    out.extend(lines[position:])
    return "".join(out)


def patched(path: Path, text: str, problems: list[str], patches: Path = PATCHES) -> str:
    """`text` with the patch for `path` applied; unchanged when it is applied already."""
    patch = patches / f"{path.name}.patch"
    if not patch.is_file():
        return text
    try:
        _, hunks = parse_patch(patch.read_text(encoding="utf-8"))
    except PatchError:
        return text  # reported by process() with the patch's name
    try:
        apply_hunks(text, hunks, reverse=True)
        return text  # applied already
    except PatchError:
        pass
    try:
        return apply_hunks(text, hunks)
    except PatchError:
        problems.append(
            f"{path.name}: patches/{patch.name} does not apply; re-create it against the new CLI output (README.md)"
        )
        return text


def process(check: bool, root: Path = ROOT) -> list[str]:
    """Problems of the catalogue at `root` (its `ui/` and `patches/`); fixes them unless `check`."""
    ui, patches = root / "ui", root / "patches"
    problems: list[str] = []
    for patch in sorted(patches.glob("*.patch")):
        try:
            target, _ = parse_patch(patch.read_text(encoding="utf-8"))
        except PatchError as exc:
            problems.append(f"patches/{patch.name}: {exc}")
            continue
        if target != f"ui/{patch.name.removesuffix('.patch')}" or not (root / target).is_file():
            problems.append(f"patches/{patch.name}: must patch {target}, an existing file named like the patch")
    for path in sorted([*ui.glob("*.tsx"), *ui.glob("*.ts")]):
        text = path.read_text(encoding="utf-8")
        new = patched(path, text, problems, patches)
        for file, literal, token in REPLACEMENTS:
            if file == path.name:
                new = new.replace(literal, token)
        if REACT_IMPORT in new and "React." not in new.replace(REACT_IMPORT, ""):
            new = new.replace(REACT_IMPORT, "", 1)
        if new != text:
            if check:
                problems.append(f"{path.name}: not post-processed; run postprocess.py")
            else:
                path.write_text(new, encoding="utf-8")
    for path in sorted([*ui.glob("*.tsx"), *ui.glob("*.ts")]):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for match in LITERAL.finditer(line):
                problems.append(f"{path.name}:{number}: literal motion value {match.group(0)!r}; use a motion token")
            if "@/hooks/" in line:
                problems.append(f"{path.name}:{number}: imports from src/hooks/, which the catalogue does not own")
    return problems


if __name__ == "__main__":
    found = process(check="--check" in sys.argv[1:])
    for problem in found:
        print(problem, file=sys.stderr)
    sys.exit(1 if found else 0)
