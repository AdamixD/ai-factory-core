"""CI check `Secrets`, part GR-SEC-002 (spec 168 US2; ADR-0057).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

CHECK = Path(__file__).resolve().parents[1] / "ci" / "check_env_files.py"
IGNORE = ".env\n.env.*\n!.env.example\n"


class EnvFilesCase(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.git("init", "--quiet")
        self.write(".gitignore", IGNORE)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def git(self, *args: str) -> None:
        subprocess.run(["git", *args], cwd=self.root, check=True, capture_output=True)

    def write(self, rel: str, text: str) -> None:
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)

    def track(self, rel: str, text: str) -> None:
        self.write(rel, text)
        self.git("add", "--force", "--", rel)

    def run_check(self) -> subprocess.CompletedProcess:
        self.git("add", ".gitignore")
        return subprocess.run([sys.executable, str(CHECK), str(self.root)], capture_output=True, text=True)

    def assertPasses(self) -> None:
        run = self.run_check()
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        self.assertIn("[ok] Env files", run.stdout)

    def assertFails(self, *texts: str) -> str:
        run = self.run_check()
        self.assertEqual(run.returncode, 1, run.stdout + run.stderr)
        self.assertIn("[FAIL] Env files", run.stdout)
        self.assertIn("GR-SEC-002", run.stdout)
        for text in texts:
            self.assertIn(text, run.stdout)
        return run.stdout


class TrackedFiles(EnvFilesCase):
    def test_clean_repository_passes(self) -> None:
        self.assertPasses()

    def test_tracked_env_fails(self) -> None:
        self.track(".env", "PORT=8000\n")
        self.assertFails(".env:")

    def test_tracked_env_variants_in_subdirectories_fail(self) -> None:
        for rel in (".env.local", "web/.env.production", "api/config/.env"):
            self.track(rel, "PORT=8000\n")
        out = self.assertFails(".env.local", "web/.env.production", "api/config/.env")
        self.assertEqual(out.count("GR-SEC-002"), 3, out)

    def test_other_example_names_fail(self) -> None:
        self.track(".env.sample", "PORT=8000\n")
        self.track(".env.template", "PORT=8000\n")
        self.assertFails(".env.sample", ".env.template")

    def test_example_in_a_subdirectory_passes(self) -> None:
        self.track("web/.env.example", "VITE_API_URL=http://localhost:8000\n")
        self.assertPasses()

    def test_similar_names_pass(self) -> None:
        self.track("docs/env.md", "text\n")
        self.track("src/environment.ts", "export {}\n")
        self.track("config/app.env.json", "{}\n")
        self.assertPasses()

    def test_untracked_env_passes(self) -> None:
        self.write(".env", "DB_PASSWORD=real-value\n")
        self.assertPasses()


class Ignored(EnvFilesCase):
    def test_env_not_ignored_fails(self) -> None:
        self.write(".gitignore", "node_modules/\n")
        self.assertFails(".gitignore", ".env is not ignored")

    def test_no_gitignore_fails(self) -> None:
        (self.root / ".gitignore").unlink()
        run = subprocess.run([sys.executable, str(CHECK), str(self.root)], capture_output=True, text=True)
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn(".env is not ignored", run.stdout)

    def test_not_a_git_work_tree_fails(self) -> None:
        with tempfile.TemporaryDirectory() as other:
            run = subprocess.run([sys.executable, str(CHECK), other], capture_output=True, text=True)
        self.assertEqual(run.returncode, 1, run.stdout)
        self.assertIn("[FAIL] Env files", run.stdout)
        self.assertIn("not a git work tree", run.stdout)


class ExampleValues(EnvFilesCase):
    def test_placeholders_and_defaults_pass(self) -> None:
        self.track(".env.example", "\n".join([
            "# Payment provider",
            "PAYMENT_API_KEY=<set-me>",
            "DB_PASSWORD=",
            'SESSION_SECRET="<generate with openssl rand -hex 32>"',
            "export GITHUB_TOKEN='<token>'",
            "SENTRY_DSN=   # optional",
            "PORT=8000",
            "LOG_LEVEL=info",
            "MONKEY=banana",
            "KEYBOARD_LAYOUT=pl",
            "",
        ]))
        self.assertPasses()

    def test_secret_values_fail_without_printing_them(self) -> None:
        self.track(".env.example", "\n".join([
            "PORT=8000",
            "DB_PASSWORD=admin123",
            "export STRIPE_KEY=sk_test_value_1",
            'Api-Token="value-2"',
            "PGPASSWORD=value-3 # local",
            "AUTHORIZATION_HEADER=Bearer value-4",
            "SESSION_COOKIE=value-5",
            "AWS_CREDENTIALS=value-6",
            "DATABASE_DSN=postgres://u:value-7@db/app",
            "",
        ]))
        out = self.assertFails(
            ".env.example:2", "DB_PASSWORD", ".env.example:3", "STRIPE_KEY", "Api-Token",
            "PGPASSWORD", "AUTHORIZATION_HEADER", "SESSION_COOKIE", "AWS_CREDENTIALS", "DATABASE_DSN",
        )
        self.assertEqual(out.count("GR-SEC-002"), 8, out)
        for value in ("admin123", "sk_test_value_1", "value-2", "value-3", "value-4", "value-5", "value-6", "value-7"):
            self.assertNotIn(value, out)

    def test_example_in_a_subdirectory_is_checked(self) -> None:
        self.track("web/.env.example", "VITE_API_KEY=abc\n")
        self.assertFails("web/.env.example:1", "VITE_API_KEY")

    def test_partial_placeholder_fails(self) -> None:
        self.track(".env.example", "API_KEY=prefix-<set-me>\n")
        self.assertFails("API_KEY")


if __name__ == "__main__":
    unittest.main()
