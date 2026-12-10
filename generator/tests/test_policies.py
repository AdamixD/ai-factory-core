"""Policy validation (spec US3, FR-003)."""

from __future__ import annotations

import unittest
from pathlib import Path

from factory import sync
from factory.policies import load_policies
from factory.scope import GRAMMAR

from .helpers import RepoCase, policy

CORE = Path(__file__).resolve().parents[2]


class CorePolicies(unittest.TestCase):
    def test_exported_policies_are_valid(self) -> None:
        policies, errors = load_policies(CORE)
        self.assertEqual(errors, [])
        self.assertEqual([p.domain for p in policies], ["api", "auth", "coordination", "data-model", "errors", "git", "interaction", "logging", "secrets", "setup"])
        self.assertEqual({p.domain for p in policies if p.always}, {"git", "interaction", "secrets"})


class PolicyDefects(RepoCase):
    def errors(self) -> list[str]:
        return load_policies(self.root)[1]

    def assertReported(self, fragment: str) -> None:
        errors = self.errors()
        self.assertTrue(any(fragment in e for e in errors), f"{fragment!r} not in {errors}")

    def test_fixture_is_valid(self) -> None:
        self.assertEqual(self.errors(), [])

    def test_duplicate_id_across_policies(self) -> None:
        self.write("policies/audit/POLICY.md", policy("audit", "[source]", [("GR-LOG-001", "MUST", "Dup.")]))
        self.assertReported("GR-LOG-001 is defined in both")
        self.assertReported("prefix GR-LOG is used by both")

    def test_several_prefixes_in_one_policy(self) -> None:
        self.write("policies/logging/POLICY.md", policy("logging", "[source]", [("GR-LOG-001", "MUST", "A."), ("GR-LGX-002", "MUST", "B.")]))
        self.assertReported("several ID prefixes")

    def test_bad_heading(self) -> None:
        self.write("policies/logging/POLICY.md", policy("logging", "[source]", [("LOG-1", "MUST", "A.")]))
        self.assertReported("is not GR-<DOM>-NNN")

    def test_bad_severity(self) -> None:
        self.write("policies/logging/POLICY.md", policy("logging", "[source]", [("GR-LOG-001", "MAY", "A.")]))
        self.assertReported("first line must be")

    def test_missing_example_pair(self) -> None:
        text = policy("logging", "[source]", [("GR-LOG-001", "MUST", "A.")]).replace("# Correct\n", "")
        self.write("policies/logging/POLICY.md", text)
        self.assertReported("one '# Incorrect' before one '# Correct'")

    def test_missing_rationale(self) -> None:
        text = policy("logging", "[source]", [("GR-LOG-001", "MUST", "A.")]).replace("Rationale: because.\n", "")
        self.write("policies/logging/POLICY.md", text)
        self.assertReported("'Rationale: …'")

    def test_frontmatter_fields(self) -> None:
        text = policy("logging", "[source]", [("GR-LOG-001", "MUST", "A.")])
        self.write("policies/logging/POLICY.md", text.replace("version: 0.1.0\n", "owner: me\n"))
        self.assertReported("missing 'version'")
        self.assertReported("unknown frontmatter field 'owner'")

    def test_domain_must_match_directory(self) -> None:
        self.write("policies/logging/POLICY.md", policy("logs", "[source]", [("GR-LOG-001", "MUST", "A.")]))
        self.assertReported("must equal the directory name")

    def test_unknown_file_class(self) -> None:
        self.write("policies/logging/POLICY.md", policy("logging", "[sources]", [("GR-LOG-001", "MUST", "A.")]))
        self.assertReported("unknown file class 'sources'")

    def test_applies_to_shape(self) -> None:
        self.write("policies/logging/POLICY.md", policy("logging", "[]", [("GR-LOG-001", "MUST", "A.")]))
        self.assertReported("applies-to must be")

    def test_always_needs_justification(self) -> None:
        self.write("policies/secrets/POLICY.md", policy("secrets", "always", [("GR-SEC-001", "MUST", "A.")]))
        self.assertReported("Always on: ")

    def test_bad_scope(self) -> None:
        self.write("policies/logging/POLICY.md", policy("logging", "[source]", [("GR-LOG-001", "MUST", "A.")], scope="team"))
        self.assertReported("scope selector 'team'")

    def test_kind_and_several_selectors_are_accepted(self) -> None:
        self.write("policies/logging/POLICY.md", policy("logging", "[source]", [("GR-LOG-001", "MUST", "A.")], scope="kind:product stack:py"))
        policies, errors = load_policies(self.root)
        self.assertEqual(errors, [])
        self.assertEqual([p.scope for p in policies if p.domain == "logging"], [("kind:product", "stack:py")])

    def test_unknown_stack_in_scope(self) -> None:
        self.write("policies/logging/POLICY.md", policy("logging", "[source]", [("GR-LOG-001", "MUST", "A.")], scope="stack:vue"))
        self.assertReported("unknown stack")

    def note(self, note: str) -> None:
        text = policy("logging", "[source]", [("GR-LOG-001", "MUST", "A."), ("GR-LOG-002", "SHOULD", "B.")])
        self.write("policies/logging/POLICY.md", text.replace("**MUST** – A.", f"**MUST** ({note}) – A."))

    def test_scope_note_is_parsed(self) -> None:
        self.note("scope: provides:api stack:py")
        policies, errors = load_policies(self.root)
        self.assertEqual(errors, [])
        first, second = next(p for p in policies if p.domain == "logging").rules
        self.assertEqual((first.scope_note, first.scope, first.sentence), ("scope: provides:api stack:py", ("provides:api", "stack:py"), "A."))
        self.assertEqual((second.scope_note, second.scope), (None, ()))

    def test_free_text_scope_note_fails(self) -> None:
        self.note("scope: type `service`")
        self.assertReported(f"GR-LOG-001: scope selector '`service`' must be {GRAMMAR}")

    def test_broken_scope_note_writes_nothing(self) -> None:
        self.note("scope: provides:cli")
        result = sync(self.root)
        self.assertTrue(any("GR-LOG-001" in e for e in result.errors), result.errors)
        self.assertFalse((self.root / ".claude/rules").exists())

    def test_unknown_selector_in_scope_note_fails(self) -> None:
        self.note("scope: provides:cli")
        self.assertReported("GR-LOG-001: scope selector 'provides:cli' names an unknown capability")


if __name__ == "__main__":
    unittest.main()
