"""CI check of the list of upstreams (spec 195, spec 304; ADR-0049, GR-AUTH-002, GR-AUTH-007, GR-AUTH-008).

Run: python3 -m unittest discover -s scripts/tests -p 'test_*.py'  (the validator runs through uvx)
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CHECK = ROOT / "scripts/ci/check_upstreams.py"
SCHEMA = ROOT / "stacks/common/managed/upstreams.schema.json"
VALID = """\
schema: 1
upstreams:
  - name: catalog
    base-url-env: CATALOG_URL
    mode: basic
    in-idp: false
    secrets: {username: CATALOG_USER, password: CATALOG_PASSWORD}
  - name: rates
    base-url-env: RATES_URL
    mode: api-key
    in-idp: false
    header: X-Api-Key
    secrets: {api-key: RATES_KEY}
  - name: billing
    base-url-env: BILLING_URL
    mode: oidc-client-credentials
    in-idp: true
    audience: api://billing
"""


@unittest.skipUnless(shutil.which("uvx"), "needs uv (uvx) for the pinned check-jsonschema")
class Upstreams(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / ".factory/schemas").mkdir(parents=True)
        shutil.copy(SCHEMA, self.root / ".factory/schemas/upstreams.schema.json")
        (self.root / "contracts").mkdir()

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def check(self, text: str | None) -> subprocess.CompletedProcess[str]:
        if text is not None:
            (self.root / "contracts/upstreams.yaml").write_text(text, encoding="utf-8")
        return subprocess.run([sys.executable, str(CHECK), str(self.root)], capture_output=True, text=True, check=False)

    def test_no_list_and_a_valid_list_pass(self) -> None:
        self.assertEqual(self.check(None).returncode, 0)
        result = self.check(VALID)
        self.assertEqual(result.returncode, 0, result.stdout)

    def test_gr_auth_002_basic_or_api_key_in_the_identity_provider_fails(self) -> None:
        for name in ("catalog", "rates"):
            with self.subTest(upstream=name):
                block = VALID.split(f"  - name: {name}\n", 1)
                text = block[0] + f"  - name: {name}\n" + block[1].replace("in-idp: false", "in-idp: true", 1)
                result = self.check(text)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("False was expected", result.stdout)
                self.assertIn("GR-AUTH-002", result.stdout)
                self.assertNotIn("GR-AUTH-007", result.stdout)

    def test_a_secret_value_or_a_query_key_without_reason_fails(self) -> None:
        result = self.check(VALID.replace("api-key: RATES_KEY", "api-key: hunter2"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("does not match", result.stdout)
        self.assertNotIn("GR-AUTH-008", result.stdout)
        result = self.check(VALID.replace("    header: X-Api-Key\n", "    header: key\n    in: query\n"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("'reason' is a required property", result.stdout)

    def test_gr_auth_007_an_oidc_upstream_needs_its_audience_in_the_identity_provider(self) -> None:
        for text in (
            VALID.replace("    audience: api://billing\n", ""),
            VALID.replace("    mode: oidc-client-credentials\n    in-idp: true", "    mode: oidc-client-credentials\n    in-idp: false"),
        ):
            result = self.check(text)
            self.assertEqual(result.returncode, 1, result.stdout)
            self.assertIn("GR-AUTH-007", result.stdout)
            self.assertNotIn("GR-AUTH-008", result.stdout)

    def test_gr_auth_008_an_oidc_upstream_holds_no_client_secret(self) -> None:
        for secret in ("client-secret", "client-id"):
            with self.subTest(secret=secret):
                text = VALID.replace(
                    "    audience: api://billing\n", f"    audience: api://billing\n    secrets: {{{secret}: BILLING_SECRET}}\n"
                )
                result = self.check(text)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("GR-AUTH-008", result.stdout)
                self.assertNotIn("GR-AUTH-007", result.stdout)


if __name__ == "__main__":
    unittest.main()
