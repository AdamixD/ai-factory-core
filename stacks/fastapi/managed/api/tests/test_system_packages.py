"""The system package list `system-packages.txt` and its reader (core US-26, #323).

Managed by ai-factory-core (stack package `fastapi`): do not edit.
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

import pytest

from scripts.system_packages import Package, SystemPackagesError, main, parse, read

API = Path(__file__).resolve().parents[1]
DASH = "\N{EN DASH}"


def test_a_package_with_a_licence_and_a_reason_is_listed() -> None:
    text = f"# comment\n\nlibpango-1.0-0  # LGPL-2.1-or-later {DASH} PDF rendering (WeasyPrint)\n"
    assert parse(text) == [Package("libpango-1.0-0", "LGPL-2.1-or-later", "PDF rendering (WeasyPrint)", 3)]


def test_a_hyphen_stands_for_the_en_dash_and_a_licence_may_have_words() -> None:
    [package] = parse("libharfbuzz0b  # MIT AND OFL-1.1 - text shaping\n")
    assert (package.licence, package.reason) == ("MIT AND OFL-1.1", "text shaping")


@pytest.mark.parametrize(
    ("line", "problem"),
    [
        ("libpango-1.0-0", "has no licence and reason"),
        ("libpango-1.0-0  #", "needs a licence and a reason"),
        ("libpango-1.0-0  # LGPL-2.1-or-later", "needs a licence and a reason"),
        (f"libpango-1.0-0  # LGPL-2.1-or-later {DASH}", "needs a licence and a reason"),
        (f"libpango-1.0-0  # {DASH} PDF rendering", "needs a licence and a reason"),
        (f"libpango=1.50  # LGPL-2.1-or-later {DASH} pinned", "is not one Debian package name"),
        (f"libpango libcairo2  # LGPL-2.1-or-later {DASH} two", "is not one Debian package name"),
        (f"LibPango  # LGPL-2.1-or-later {DASH} upper case", "is not one Debian package name"),
        (f"# LGPL-2.1-or-later {DASH} no name  x", None),
    ],
)
def test_a_line_without_a_name_licence_or_reason_is_refused_by_its_number(
    line: str, problem: str | None
) -> None:
    text = f"# header\n{line}\n"
    if problem is None:
        assert parse(text) == []
        return
    with pytest.raises(SystemPackagesError) as caught:
        parse(text, "api/system-packages.txt")
    [message] = caught.value.problems
    assert message.startswith("api/system-packages.txt:2: ")
    assert problem in message


def test_every_bad_line_is_named_and_a_duplicate_is_refused() -> None:
    text = f"libfoo  # MIT {DASH} a\nlibfoo  # MIT {DASH} b\nlibbar\n"
    with pytest.raises(SystemPackagesError) as caught:
        parse(text)
    assert [problem.split(": ")[0] for problem in caught.value.problems] == [
        "system-packages.txt:2",
        "system-packages.txt:3",
    ]
    assert "listed already on line 1" in caught.value.problems[0]


def test_a_missing_file_lists_nothing(tmp_path: Path) -> None:
    assert read(tmp_path / "system-packages.txt") == []


def test_the_products_file_is_valid() -> None:
    read(API / "system-packages.txt")


def test_names_prints_one_name_per_line_and_check_prints_nothing(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "system-packages.txt"
    path.write_text(f"libpango-1.0-0  # LGPL-2.1-or-later {DASH} PDF\nlibharfbuzz0b  # MIT - shaping\n")
    assert main(["names", str(path)]) == 0
    assert capsys.readouterr().out == "libpango-1.0-0\nlibharfbuzz0b\n"
    assert main(["check", str(path)]) == 0
    assert capsys.readouterr().out == ""


def test_a_bad_file_exits_1_and_prints_no_name(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "system-packages.txt"
    path.write_text(f"libpango-1.0-0  # LGPL-2.1-or-later {DASH} PDF\nlibcairo2\n")
    assert main(["names", str(path)]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert captured.err.startswith(f"{path}:2: libcairo2 has no licence and reason")


def test_it_runs_as_a_file_without_the_application(tmp_path: Path) -> None:
    """CI runs it with the runner's python3 before `uv sync`: the standard library only."""
    path = tmp_path / "system-packages.txt"
    path.write_text(f"libpango-1.0-0  # LGPL-2.1-or-later {DASH} PDF\n")
    result = subprocess.run(
        [sys.executable, "-I", str(API / "scripts" / "system_packages.py"), "names", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert (result.returncode, result.stdout, result.stderr) == (0, "libpango-1.0-0\n", "")
