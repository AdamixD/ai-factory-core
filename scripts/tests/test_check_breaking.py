"""Tests of scripts/ci/check_breaking.py (CI `Commit messages`, NFR-12, GR-GIT-009, core ADR-0074)."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "ci"))
import check_breaking as cb  # noqa: E402

ENV = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
       "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid", "LC_ALL": "C"}

STACK = """schema: 1
provides: [api, data]
managed:
  - {from: stacks/x/managed/ci.yml, to: .github/workflows/x.yml}
  - {from: scripts/a.py, to: scripts/a.py}
  - {from: scripts/ci/check_x.py, to: scripts/ci/check_x.py}
"""

DDL = """-- Generated.

CREATE TABLE depot (
    depot_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    depot_code varchar(20) NOT NULL,
    depot_name varchar(200),
    audit_create_ts timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT pk_depot PRIMARY KEY (depot_key)
);
COMMENT ON TABLE depot IS 'Depot: A place.';

CREATE TABLE bay (
    bay_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,
    depot_key bigint NOT NULL,
    CONSTRAINT pk_bay PRIMARY KEY (bay_key)
);
"""


class Repo(unittest.TestCase):
    """A throwaway repository: `develop` with a seed, the work on `feat/1-x`."""

    kind = "core"
    seed: dict[str, str] = {}

    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.old = os.getcwd()
        os.chdir(self.tmp.name)
        self.addCleanup(os.chdir, self.old)
        patcher = mock.patch.dict(os.environ, ENV)
        patcher.start()
        self.addCleanup(patcher.stop)
        self.git("init", "-q", "-b", "develop")
        files = {".factory/factory.yaml": f"schema: 1\nkind: {self.kind}\n", **self.seed}
        self.change(files, "seed")
        self.git("switch", "-q", "-c", "feat/1-x")

    def git(self, *args: str) -> str:
        return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()

    def change(self, files: dict[str, str | None], message: str = "change") -> None:
        for name, text in files.items():
            path = Path(name)
            if text is None:
                self.git("rm", "-q", name)
                continue
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
            self.git("add", name)
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def check(self, title: str = "feat: #1 change", body: str = "") -> tuple[int, str]:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cb.main(["--title", title, "--base", "develop", "--body", body])
        return code, out.getvalue() + err.getvalue()

    def signals(self) -> list[tuple[str, str]]:
        diff = cb.Diff("develop", "HEAD")
        found = cb.core_signals(diff) if self.kind == "core" else cb.product_signals(diff)
        return [(s.level, s.ident) for s in found]


class CoreSignals(Repo):
    seed = {
        "stacks/x/stack.yaml": STACK,
        "stacks/x/managed/ci.yml": "on: pull_request\n",
        "stacks/common/managed/m.schema.json": "{}\n",
        "scripts/tests/fixtures/data-model/f/data-model.md": "model\n",
        "scripts/tests/fixtures/data-model/f/factory.yaml": "kind: product\n",
        "scripts/tests/fixtures/data-model/f/expected/schema.sql": "CREATE TABLE a ();\n",
        "stacks/y/golden/docs/data-model.md": "model\n",
        "stacks/y/golden/docs/generated/schema.sql": "CREATE TABLE a ();\n",
        "skills/af-x/SKILL.md": "skill\n",
        "agents/af-x.md": "agent\n",
        "policies/git/POLICY.md": "### GR-GIT-001\n**MUST** – one\n",
        "policies/old/POLICY.md": "### GR-OLD-001\n**SHOULD** – one\n",
        "generator/factory/profile.py": "x = 1\n",
        "docs/a.md": "a\n",
        "scripts/a.py": "a = 1\n",
        "scripts/ci/check_x.py": "x = 1\n",
        "scripts/ci/core_only.py": "x = 1\n",
    }

    def test_no_signal(self) -> None:
        self.change({"docs/a.md": "b\n"})
        self.assertEqual(self.signals(), [])
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("none detected", out)

    def test_s1_ddl_of_an_unchanged_model(self) -> None:
        self.change({"scripts/tests/fixtures/data-model/f/expected/schema.sql": "CREATE TABLE b ();\n"})
        self.assertEqual(self.signals(), [("FAIL", "S1")])
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("::error::S1", out)
        self.assertIn("core ADR-0068 point 6", out)

    def test_s1_golden_ddl(self) -> None:
        self.change({"stacks/y/golden/docs/generated/schema.sql": "CREATE TABLE b ();\n"})
        self.assertEqual(self.signals(), [("FAIL", "S1")])

    def test_w5_ddl_with_its_model(self) -> None:
        self.change({"scripts/tests/fixtures/data-model/f/expected/schema.sql": "CREATE TABLE b ();\n",
                     "scripts/tests/fixtures/data-model/f/data-model.md": "model 2\n"})
        self.assertEqual(self.signals(), [("WARN", "W5")])
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("::warning::W5", out)

    def test_new_fixture_is_no_signal(self) -> None:
        self.change({"scripts/tests/fixtures/data-model/g/data-model.md": "model\n",
                     "scripts/tests/fixtures/data-model/g/expected/schema.sql": "CREATE TABLE a ();\n"})
        self.assertEqual(self.signals(), [])

    def test_s2_managed_path_goes(self) -> None:
        self.change({"stacks/x/stack.yaml": STACK.replace("  - {from: scripts/a.py, to: scripts/a.py}\n", "")})
        self.assertEqual(self.signals(), [("FAIL", "S2")])

    def test_s2_managed_path_renamed(self) -> None:
        self.change({"stacks/x/stack.yaml": STACK.replace("to: scripts/a.py", "to: scripts/b.py")})
        self.assertEqual(self.signals(), [("FAIL", "S2")])

    def test_managed_path_added_is_no_signal(self) -> None:
        self.change({"stacks/x/stack.yaml": STACK + "  - {from: scripts/c.py, to: scripts/c.py}\n"})
        self.assertEqual(self.signals(), [])

    def test_s2_policy_domain_goes(self) -> None:
        self.change({"policies/old/POLICY.md": None})
        self.assertEqual(self.signals(), [("FAIL", "S2")])

    def test_s3_skill_and_agent_go(self) -> None:
        self.change({"skills/af-x/SKILL.md": None, "agents/af-x.md": None})
        self.assertEqual(sorted(self.signals()), [("FAIL", "S3"), ("FAIL", "S3")])

    def test_s4_capability_goes(self) -> None:
        self.change({"stacks/x/stack.yaml": STACK.replace("[api, data]", "[api]")})
        self.assertEqual(self.signals(), [("FAIL", "S4")])

    def test_warnings(self) -> None:
        self.change({"stacks/x/managed/ci.yml": "on: push\n",
                     "stacks/common/managed/m.schema.json": "{\"type\": \"object\"}\n",
                     "policies/git/POLICY.md": "### GR-GIT-001\n**MUST** – one\n### GR-GIT-002\n**MUST** – two\n",
                     "generator/factory/profile.py": "x = 2\n"})
        self.assertEqual(sorted(self.signals()), [("WARN", "W1"), ("WARN", "W2"), ("WARN", "W3"), ("WARN", "W4")])
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_w1_a_managed_check_changes(self) -> None:
        self.change({"scripts/ci/check_x.py": "x = 2\n", "scripts/a.py": "a = 2\n", "scripts/ci/core_only.py": "x = 2\n"})
        self.assertEqual(self.signals(), [("WARN", "W1")])
        _, out = self.check()
        self.assertIn("scripts/ci/check_x.py", out)

    def test_policy_without_a_new_must_is_no_signal(self) -> None:
        self.change({"policies/git/POLICY.md": "### GR-GIT-001\n**MUST** – one, reworded\n"})
        self.assertEqual(self.signals(), [])

    def test_marked_title_passes(self) -> None:
        self.change({"skills/af-x/SKILL.md": None})
        code, out = self.check(title="feat!: #1 drop af-x")
        self.assertEqual(code, 0, out)
        self.assertIn("::notice::S3", out)
        code, out = self.check(title="refactor(skills)!: #1 drop af-x")
        self.assertEqual(code, 0, out)

    def test_waiver_line(self) -> None:
        self.change({"skills/af-x/SKILL.md": None})
        code, out = self.check(body="Why\n\nNot breaking: af-x was never released.\n")
        self.assertEqual(code, 0, out)
        self.assertIn("::notice::S3", out)
        code, out = self.check(body="Not breaking:\n")
        self.assertEqual(code, 1, out)
        code, out = self.check(body="  Not breaking: indented\n")
        self.assertEqual(code, 1, out)

    def test_body_file_and_equals_form(self) -> None:
        self.change({"skills/af-x/SKILL.md": None})
        Path("body.md").write_text("- a list first\n\nNot breaking: af-x was never released.\n")
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cb.main(["--title", "feat: #1 x", "--base", "develop", "--body-file", "body.md"])
        self.assertEqual(code, 0, out.getvalue() + err.getvalue())
        with redirect_stdout(out), redirect_stderr(err):
            code = cb.main(["--title", "feat: #1 x", "--base", "develop",
                            "--body=- a list first\nNot breaking: af-x was never released."])
        self.assertEqual(code, 0, out.getvalue() + err.getvalue())
        with redirect_stdout(out), redirect_stderr(err):
            code = cb.main(["--title", "feat: #1 x", "--base", "develop", "--body=- a list only"])
        self.assertEqual(code, 1, out.getvalue() + err.getvalue())

    def test_missing_body_file_is_a_usage_error(self) -> None:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cb.main(["--title", "feat: #1 x", "--base", "develop", "--body-file", "nope.md"])
        self.assertEqual(code, 2)

    def test_merge_base_ignores_the_base_moving_on(self) -> None:
        self.git("switch", "-q", "develop")
        self.change({"skills/af-x/SKILL.md": None}, "develop drops af-x")
        self.git("switch", "-q", "feat/1-x")
        self.change({"docs/a.md": "b\n"})
        self.assertEqual(self.signals(), [])

    def test_unknown_base_is_a_usage_error(self) -> None:
        out, err = StringIO(), StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = cb.main(["--title", "feat: #1 x", "--base", "nope"])
        self.assertEqual(code, 2)


class ProductSignals(Repo):
    kind = "product"
    seed = {
        "docs/generated/schema.sql": DDL,
        "contracts/openapi.yaml": "openapi: 3.1.0\n",
        ".env.example": "DATABASE_URL=<set-me>\nAPI_KEY=<set-me>\n",
        "skills/af-x/SKILL.md": "a product never runs core's signals\n",
    }

    def test_core_signals_do_not_run_in_a_product(self) -> None:
        self.change({"skills/af-x/SKILL.md": None})
        code, out = self.check()
        self.assertEqual(code, 0, out)

    def test_p1_table_dropped(self) -> None:
        self.change({"docs/generated/schema.sql": DDL.split("\nCREATE TABLE bay")[0]})
        self.assertEqual(self.signals(), [("FAIL", "P1")])
        code, out = self.check()
        self.assertEqual(code, 1, out)
        self.assertIn("table bay is dropped", out)

    def test_p1_column_dropped(self) -> None:
        self.change({"docs/generated/schema.sql": DDL.replace("    depot_name varchar(200),\n", "")})
        self.assertEqual(self.signals(), [("FAIL", "P1")])

    def test_p1_type_changed(self) -> None:
        self.change({"docs/generated/schema.sql": DDL.replace("depot_code varchar(20)", "depot_code varchar(10)")})
        self.assertEqual(self.signals(), [("FAIL", "P1")])

    def test_p1_column_becomes_not_null(self) -> None:
        self.change({"docs/generated/schema.sql": DDL.replace("depot_name varchar(200),", "depot_name varchar(200) NOT NULL,")})
        self.assertEqual(self.signals(), [("FAIL", "P1")])

    def test_p1_new_not_null_column_without_default(self) -> None:
        self.change({"docs/generated/schema.sql": DDL.replace(
            "    depot_name varchar(200),\n", "    depot_name varchar(200),\n    region_code varchar(5) NOT NULL,\n")})
        self.assertEqual(self.signals(), [("FAIL", "P1")])

    def test_expand_is_no_signal(self) -> None:
        added = DDL.replace("    depot_name varchar(200),\n",
                            "    depot_name varchar(200),\n    region_code varchar(5),\n"
                            "    open_ts timestamp with time zone DEFAULT now() NOT NULL,\n")
        added += "\nCREATE TABLE part (\n    part_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL,\n" \
                 "    part_code varchar(20) NOT NULL,\n    CONSTRAINT pk_part PRIMARY KEY (part_key)\n);\n"
        self.change({"docs/generated/schema.sql": added.replace("'Depot: A place.'", "'Depot: A site.'")})
        self.assertEqual(self.signals(), [])

    def test_first_schema_is_no_signal(self) -> None:
        self.change({"docs/generated/schema.sql": None}, "drop")
        self.git("branch", "-f", "develop", "HEAD")
        self.change({"docs/generated/schema.sql": DDL})
        self.assertEqual(self.signals(), [])

    def test_p2_and_p3_warn(self) -> None:
        self.change({"contracts/openapi.yaml": "openapi: 3.1.1\n", ".env.example": "DATABASE_URL=<set-me>\nNEW=<x>\n"})
        self.assertEqual(sorted(self.signals()), [("WARN", "P2"), ("WARN", "P3")])
        code, out = self.check()
        self.assertEqual(code, 0, out)
        self.assertIn("variable API_KEY goes", out)

    def test_non_ascii_ddl_under_an_ascii_locale(self) -> None:
        """git output is read as UTF-8 whatever the locale: a Polish comment in the DDL still parses."""
        polish = DDL.replace("'Depot: A place.'", "'Depot: Miejsce – zażółć gęślą jaźń.'")
        self.change({"docs/generated/schema.sql": polish}, "polish")
        self.git("branch", "-f", "develop", "HEAD")
        self.change({"docs/generated/schema.sql": polish.split("\nCREATE TABLE bay")[0]})
        env = {**os.environ, "LC_ALL": "C", "LANG": "C", "PYTHONCOERCECLOCALE": "0", "PYTHONUTF8": "0"}
        done = subprocess.run([sys.executable, "-X", "utf8=0", str(Path(cb.__file__)), "--title", "feat: #1 x",
                               "--base", "develop"], capture_output=True, text=True, env=env)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("table bay is dropped", done.stdout)

    def test_missing_profile_counts_as_product(self) -> None:
        self.change({".factory/factory.yaml": None, "docs/generated/schema.sql": DDL.split("\nCREATE TABLE bay")[0]})
        code, out = self.check()
        self.assertEqual(code, 1, out)


class DdlTables(unittest.TestCase):
    def test_parses_the_generated_columns(self) -> None:
        tables = cb.ddl_tables(DDL)
        self.assertEqual(sorted(tables), ["bay", "depot"])
        self.assertEqual(tables["depot"]["depot_key"], ("bigint", True, True))
        self.assertEqual(tables["depot"]["depot_code"], ("varchar(20)", True, False))
        self.assertEqual(tables["depot"]["depot_name"], ("varchar(200)", False, False))
        self.assertEqual(tables["depot"]["audit_create_ts"], ("timestamp with time zone", True, True))
        self.assertNotIn("CONSTRAINT", tables["depot"])

    def test_parses_the_service_order_fixture(self) -> None:
        root = Path(__file__).resolve().parent / "fixtures" / "data-model" / "service-order" / "expected" / "schema.sql"
        tables = cb.ddl_tables(root.read_text())
        self.assertIn("app_user", tables)
        self.assertEqual(tables["app_user"]["subject_id"], ("varchar(100)", True, False))
        self.assertTrue(all(columns for columns in tables.values()))


if __name__ == "__main__":
    unittest.main()
