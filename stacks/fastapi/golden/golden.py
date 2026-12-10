#!/usr/bin/env python3
"""Golden slice of the stack package `fastapi` (core only; spec 195, plan decision 8).

`overlay <product>` only lays the slice over the product and commits it (the base of the evals
of `af-fastapi`). `run <product>` lays the slice over a product made by `factory init --stack fastapi`
(`contracts/`, `docs/`, `api/`, `tests/`, and the `data-model:` block `name: Golden`, `schema: golden`
in `.factory/factory.yaml`, which names the files of its model package), then proves that it passes
every gate – the data model checks included (core US-32) – and that each mutation fails the step
that should catch it, and that it leaves the cheap checks (ruff, import layers) green except the one
it names. The image is built and smoke-tested with the slice's baseline migration (core US-26), so
`/ready` is proven 503 before the migration step and 200 after it, and smoke-tested again on a fresh
PostgreSQL volume, as a product's `API image` job runs it (#382):

| Mutation | Must fail |
|---|---|
| a response field missing from the canon | gate 1 (structure) |
| a planned operation the application exposes (`x-planned`) | gate 1 (structure) |
| an operation whose role differs from the canon's `oauth2` scope | gate 1 (structure) |
| a required response field removed from a 1.0.0 canon | gate 2 (breaking) |
| an operation answering a status the canon does not list | gate 3 (behaviour) |
| an invariant refused with a code its vector does not name | gate 3 (behaviour, ST202, #403) |
| a 422 for an invariant the canon does not name in `x-invariants` | gate 3 (behaviour, ST202, #403) |
| an invariant's 422 whose problem breaks the canon's schema | gate 3 (behaviour, every other check still runs, #403) |
| `contracts/` changed without its feature's spec | the canon check (`check_contract.py`) |
| a decimal declared as `type: number` | GR-API-001 (`check_contract.py`) |
| a surrogate key in the contract (`itemKey`) | GR-DATA-013 (`check_contract.py`) |
| a hand-edited file of the model package | GR-DATA-012 (`data_model_package.py --check`) |
| a drifted column in `schema.sql` | the schema comparison |
| an identity key drifted in `schema.sql` (`BY DEFAULT`) | the schema comparison |
| a column comment of `schema.sql` that no migration sets | the schema comparison (core ADR-0093) |
| a model that differs from the migrations | the database checks |
| a second Alembic head | the database checks |
| a migration Squawk flags (a blocking index) | the database checks (Squawk) |
| `import sqlmodel` | ruff (ADR-0052) |
| `HTTPBasic` in application code | ruff (GR-AUTH-003) |
| `basic` on an upstream with `in-idp: true` | the list check (GR-AUTH-002) |
| a `/v1` operation without a role | the rule tests (GR-AUTH-004) |
| a provider claim name (`oid`) in application code | the rule tests (GR-AUTH-006) |
| application code reading the caller's token (`inbound_token`) | the rule tests (GR-AUTH-007) |
| a client secret in an OIDC upstream's entry | the list check (GR-AUTH-008) |
| a required role missing from `contracts/idp.yaml` | the manifest test (core US-27) |
| a wrong vector case (`12.3456` marked valid) | the vector runner (pytest, FR-29) |
| a built operation whose vector has no registry entry (`x-planned` removed) | the vector runner (pytest, #395) |

Then the Blob emulator (core T-74): the step of the product's managed workflow that starts it runs
as the job `API database` runs it, first on the template's lock, where it must start nothing, then
with `azure-storage-blob` added, where it must start the service `azurite` of `api/compose.yaml`;
a test marked `db` then puts, reads and deletes a blob on it.

PostgreSQL runs from the product's managed `api/compose.yaml` (DB_PORT and
COMPOSE_PROJECT_NAME may be set). Exit code 0 = as expected, 1 = a step or a mutation did not
behave as expected, 64 = usage. Standard library only.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import textwrap
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

GOLDEN = Path(__file__).resolve().parent
CORE = GOLDEN.parents[2]
# The evals of af-fastapi lay these fixtures over the golden slice; the ones with a data model carry
# its generated files, which must stay the generators' output (core US-32, AC US4/2).
EVAL_FIXTURES = CORE / "skills" / "af-fastapi" / "evals" / "fixture"
OVERLAY = ("contracts", "docs", "api", "tests")
# The model's name fixes the file names of its package (docs/generated/data-model/Golden_*.csv).
DATA_MODEL = "data-model:\n  name: Golden\n  schema: golden\n"
GIT_ENV = {
    "GIT_AUTHOR_NAME": "golden",
    "GIT_AUTHOR_EMAIL": "golden@example.invalid",
    "GIT_COMMITTER_NAME": "golden",
    "GIT_COMMITTER_EMAIL": "golden@example.invalid",
}
IMAGE = "api-golden:local"
STALE = "api-golden:stale"  # a second tag of IMAGE for a `migrate` container left by an earlier run
# The image smoke as a shell script (#382). On a running `db`: an earlier run's `migrate` container
# with another image is left in place, and the smoke must neither recreate `db` nor start that
# container. On a fresh volume, as in a product's `API image` job: afterwards `db` must hold the
# product's database (user and name from the product's settings, as the smoke and compose read
# them) and no throwaway `image_smoke_<hex>` database.
COMPOSE = "docker compose -f compose.yaml"
SMOKE_RUNNING_DB = f"""set -e
docker tag {IMAGE} {STALE}
API_IMAGE={STALE} {COMPOSE} --profile app create --no-recreate --no-build --pull never migrate
before="$({COMPOSE} ps -q db)"
uv run python -m scripts.image_smoke --image {IMAGE}
test "$before" = "$({COMPOSE} ps -q db)" || {{ echo "the image smoke recreated the running db" >&2; exit 1; }}
"""
SMOKE_FRESH_VOLUME = rf"""set -e
{COMPOSE} down --volumes
uv run python -m scripts.image_smoke --image {IMAGE}
set -- $(uv run python -c "from app.core.settings import get_settings as s; print(s().db_user, s().db_name)")
left="$({COMPOSE} exec -T db psql -v ON_ERROR_STOP=1 -U "$1" -d "$2" -tAc \
  "SELECT count(*) FROM pg_database WHERE datname LIKE 'image\_smoke\_%'")"
test "$left" = 0 || {{ echo "the image smoke left $left throwaway databases" >&2; exit 1; }}
"""
# The planned vector (#395): the runner passes and reports note.json as waiting for its operation.
PLANNED_VECTOR = """set -e
out="$(uv run pytest -rs tests/test_invariants.py)" || { printf '%s\\n' "$out"; exit 1; }
printf '%s\\n' "$out" | grep -F "tests/vectors/note.json"
"""
CHECKS = [
    ("data model", ["python3", "scripts/data_model_ddl.py", "--check"]),
    ("model package", ["python3", "scripts/data_model_package.py", "--check"]),
    ("diagrams", ["python3", "scripts/data_model_diagram.py", "--check"]),
    ("ruff", ["uv", "run", "ruff", "check", "--ignore-noqa", "."]),
    ("format", ["uv", "run", "ruff", "format", "--check", "."]),
    ("mypy", ["uv", "run", "mypy"]),
    ("import layers", ["uv", "run", "lint-imports"]),
    ("tests", ["uv", "run", "pytest"]),
    ("planned vector", ["sh", "-c", PLANNED_VECTOR]),
    ("vectors", ["python3", "../scripts/ci/check_vectors.py", ".."]),
    ("database checks", ["uv", "run", "python", "-m", "scripts.db_checks"]),
    (
        "contract gates",
        ["uv", "run", "python", "-m", "scripts.gates", "all", "--base", "HEAD"],
    ),
    # The image with a real migration (core US-26): /ready is 503 until the migration step has run.
    ("image", ["docker", "build", "-q", "-f", "Dockerfile", "-t", IMAGE, ".."]),
    ("image smoke", ["sh", "-c", SMOKE_RUNNING_DB]),
    ("image smoke, fresh volume", ["sh", "-c", SMOKE_FRESH_VOLUME]),
]
# The Blob emulator (core T-74): the workflow step, the SDK the product locks to opt in, and a test.
BLOB_STEP = "Azure Blob Storage emulator from api/compose.yaml when api/uv.lock locks azure-storage-blob"
BLOB_SDK = "azure-storage-blob==12.31.1"
BLOB_TEST = '''"""Golden Blob step (core T-74): put, read and delete a blob on the emulator of compose.yaml."""

from __future__ import annotations

import os
import secrets

import pytest
from azure.storage.blob import BlobServiceClient


@pytest.mark.db
def test_put_read_and_delete_a_blob() -> None:
    service = BlobServiceClient.from_connection_string(os.environ["BLOB_CONNECTION_STRING"])
    container = service.create_container(f"golden-{secrets.token_hex(4)}")
    try:
        container.upload_blob("report.bin", b"\\x00golden\\xff")
        assert container.download_blob("report.bin").readall() == b"\\x00golden\\xff"
        container.delete_blob("report.bin")
        assert [blob.name for blob in container.list_blobs()] == []
    finally:
        container.delete_container()
'''
AT_ROOT = ("data model", "model package", "diagrams")  # CHECKS run at the product root, not in api/
CHEAP = ("ruff", "import layers")  # CHECKS rerun after each mutation: a mutation breaks only its own


def run(argv: list[str], cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        argv,
        cwd=cwd,
        capture_output=True,
        text=True,
        env={**os.environ, **GIT_ENV, **(env or {})},
        check=False,
    )


def edit(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if old not in text:
        raise SystemExit(f"golden: {path} lacks {old!r}; update the mutation")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")


@dataclass
class Mutation:
    name: str
    apply: Callable[[Path], None]
    command: list[str]
    expected: str  # a fragment of the failing output
    cwd: str = "api"  # relative to the product
    commit: bool = False  # commit the mutation first (checks that compare with a base)
    breaks: tuple[str, ...] = ()  # the CHEAP checks it is expected to fail


def mutations(product: Path) -> list[Mutation]:
    api = product / "api"
    gates = ["uv", "run", "python", "-m", "scripts.gates"]
    return [
        Mutation(
            "a response field missing from the canon",
            lambda p: edit(
                api / "app/items/schemas.py",
                "\n    @classmethod\n",
                '\n    owner: str = "golden"\n\n    @classmethod\n',
            ),
            [*gates, "structure"],
            "gate 1 (structure)",
        ),
        Mutation(
            "a planned operation the application exposes",
            lambda p: edit(
                p / "contracts/openapi.yaml",
                "summary: Get an item\n",
                "summary: Get an item\n      x-planned: T-2\n",
            ),
            [*gates, "structure"],
            "GET /v1/items/{itemId} is planned (T-2) but the application exposes it",
        ),
        Mutation(
            "an operation whose role differs from the canon",
            lambda p: edit(
                p / "contracts/openapi.yaml",
                "summary: Get an item\n      security:\n        - oauth2: [Item.Reader]",
                "summary: Get an item\n      security:\n        - oauth2: [Item.Author]",
            ),
            [*gates, "structure"],
            "gate 1 (structure): the application differs from the canon",
        ),
        Mutation(
            "a required response field removed from a 1.0.0 canon",
            lambda p: edit(
                p / "contracts/openapi.yaml",
                "required: [id, categoryId, itemName, noteDesc, sharePct]",
                "required: [id, categoryId, itemName, noteDesc]",
            ),
            [*gates, "breaking", "--base", "HEAD"],
            "gate 2 (breaking)",
        ),
        Mutation(
            "an operation answering a status the canon does not list",
            lambda p: edit(
                api / "app/items/router.py",
                '    dependencies=[require_role("Item.Reader")],\n    responses=problem_responses(401, 403),\n',
                '    dependencies=[require_role("Item.Reader")],\n    status_code=status.HTTP_202_ACCEPTED,\n'
                "    responses=problem_responses(401, 403),\n",
            ),
            [*gates, "behaviour"],
            "gate 3 (behaviour)",
        ),
        # Gate 3 accepts BR-03's 422 only with the vector's errorCode and its x-invariants (#403).
        Mutation(
            "an invariant refused with a code its vector does not name",
            lambda p: edit(
                api / "app/items/schemas.py",
                'LARGE_SHARE_WITHOUT_NOTE = "large-share-without-note"',
                'LARGE_SHARE_WITHOUT_NOTE = "large-share-note-missing"',
            ),
            [*gates, "behaviour"],
            "ST202 Schema-valid request rejected",
        ),
        Mutation(
            "a 422 for an invariant the canon does not name",
            lambda p: edit(p / "contracts/openapi.yaml", "      x-invariants: [large-share-note]\n", ""),
            [*gates, "behaviour"],
            "ST202 Schema-valid request rejected",
        ),
        Mutation(  # only BR-03's refusal breaks the Problem schema (an error without its detail)
            "an invariant's 422 whose problem breaks the canon's schema",
            lambda p: edit(
                api / "app/core/problems.py",
                '    return problem(422, detail="The request is not valid.", errors=errors)\n',
                '    if errors[0]["code"] == "large-share-without-note":\n'
                '        del errors[0]["detail"]\n'
                '    return problem(422, detail="The request is not valid.", errors=errors)\n',
            ),
            [*gates, "behaviour"],
            "Response violates schema",
        ),
        Mutation(
            "contracts/ changed without its feature's spec",
            lambda p: edit(
                p / "contracts/openapi.yaml",
                "summary: Get an item",
                "summary: Read an item",
            ),
            ["python3", "scripts/ci/check_contract.py", "--base", "HEAD~1"],
            "canon check, ADR-0050",
            cwd=".",
            commit=True,
        ),
        Mutation(
            "a decimal declared as type: number",
            lambda p: edit(
                p / "contracts/openapi.yaml",
                "          type: string\n          format: decimal",
                "          type: number\n          format: decimal",
            ),
            ["python3", "scripts/ci/check_contract.py"],
            "GR-API-001",
            cwd=".",
        ),
        Mutation(
            "a surrogate key in the contract",
            lambda p: edit(
                p / "contracts/openapi.yaml",
                "        id:\n          type: string\n          format: uuid\n          readOnly: true\n",
                "        itemKey:\n          type: integer\n"
                "        id:\n          type: string\n          format: uuid\n          readOnly: true\n",
            ),
            ["python3", "scripts/ci/check_contract.py"],
            "GR-DATA-013",
            cwd=".",
        ),
        Mutation(
            "a hand-edited file of the model package",
            lambda p: edit(
                p / "docs/generated/data-model/Golden_Tables.csv",
                "A thing stored by the golden slice",
                "A thing kept by the golden slice",
            ),
            ["python3", "scripts/data_model_package.py", "--check"],
            "GR-DATA-012",
            cwd=".",
        ),
        Mutation(
            "a drifted column in schema.sql",
            lambda p: edit(
                p / "docs/generated/schema.sql",
                "item_name varchar(200) NOT NULL",
                "item_name varchar(201) NOT NULL",
            ),
            ["uv", "run", "python", "-m", "scripts.schema_compare"],
            "column item_name",
        ),
        Mutation(  # a comment-only change of the model needs a migration (core ADR-0093)
            "a column comment of schema.sql that no migration sets",
            lambda p: edit(
                p / "docs/generated/schema.sql",
                "'Item Name: Name of the item.'",
                "'Item Name: Name of the item. Class: confidential.'",
            ),
            ["uv", "run", "python", "-m", "scripts.schema_compare"],
            "op.execute(\"COMMENT ON COLUMN item.item_name IS 'Item Name: Name of the item. Class: confidential.';\")",
        ),
        Mutation(
            "an identity key drifted in schema.sql",
            lambda p: edit(
                p / "docs/generated/schema.sql",
                "item_key bigint GENERATED ALWAYS AS IDENTITY NOT NULL",
                "item_key bigint GENERATED BY DEFAULT AS IDENTITY NOT NULL",
            ),
            ["uv", "run", "python", "-m", "scripts.schema_compare"],
            "column item_key",
        ),
        Mutation(
            "a model that differs from the migrations",
            lambda p: edit(
                api / "app/items/models.py", "Numeric(38, 18)", "Numeric(38, 17)"
            ),
            ["uv", "run", "python", "-m", "scripts.db_checks"],
            "the models differ from the migrations",
        ),
        Mutation(
            "a second Alembic head",
            lambda p: (api / "migrations/versions/0002_other.py").write_text(
                'revision = "0002"\ndown_revision = None\nbranch_labels = None\ndepends_on = None\n\n\n'
                "def upgrade() -> None:\n    pass\n\n\ndef downgrade() -> None:\n    pass\n",
                encoding="utf-8",
            ),
            ["uv", "run", "python", "-m", "scripts.db_checks"],
            "heads",
        ),
        Mutation(
            "a migration Squawk flags (a blocking index)",
            lambda p: (api / "migrations/versions/0002_note_index.py").write_text(
                '"""A blocking index (golden mutation)."""\n\nfrom alembic import op\n\n'
                'revision = "0002"\ndown_revision = "0001"\nbranch_labels = None\ndepends_on = None\n\n\n'
                'def upgrade() -> None:\n    op.create_index("ix_item_note_desc", "item", ["note_desc"])\n\n\n'
                'def downgrade() -> None:\n    op.drop_index("ix_item_note_desc", table_name="item")\n',
                encoding="utf-8",
            ),
            ["uv", "run", "python", "-m", "scripts.db_checks"],
            "Squawk",
        ),
        Mutation(
            "import sqlmodel",
            lambda p: edit(
                api / "app/items/models.py",
                "from app.core.db import Base\n",
                "from app.core.db import Base\nimport sqlmodel  # noqa: F401\n",
            ),
            ["uv", "run", "ruff", "check", "--ignore-noqa", "."],
            "ADR-0052",
            breaks=("ruff",),
        ),
        Mutation(
            "HTTPBasic in application code",
            lambda p: edit(
                api / "app/items/router.py",
                "from fastapi import APIRouter, Depends, Path, status\n",
                "from fastapi import APIRouter, Depends, Path, status\nfrom fastapi.security import HTTPBasic\n",
            ),
            ["uv", "run", "ruff", "check", "--ignore-noqa", "."],
            "GR-AUTH-003",
            breaks=("ruff",),
        ),
        Mutation(
            "basic on an upstream with in-idp: true",
            lambda p: edit(
                p / "contracts/upstreams.yaml",
                "    mode: basic\n    in-idp: false",
                "    mode: basic\n    in-idp: true",
            ),
            ["python3", "scripts/ci/check_upstreams.py"],
            "GR-AUTH-002",
            cwd=".",
        ),
        Mutation(
            "a /v1 operation without a role",
            lambda p: edit(
                api / "app/items/router.py",
                '    dependencies=[require_role("Item.Reader")],\n    responses=problem_responses(401, 403),\n',
                "    responses=problem_responses(401, 403),\n",
            ),
            ["uv", "run", "pytest", "-q", "-p", "no:cacheprovider", "tests/rules/test_oidc_rules.py"],
            "GR-AUTH-004",
        ),
        Mutation(
            "a provider claim name in application code",
            lambda p: edit(
                api / "app/items/service.py",
                "        return repository.list_all(self.session)\n",
                '        return repository.list_all(self.session)\n\n\nOWNER_CLAIM = "oid"\n',
            ),
            ["uv", "run", "pytest", "-q", "-p", "no:cacheprovider", "tests/rules/test_oidc_rules.py"],
            "GR-AUTH-006",
        ),
        Mutation(
            "application code reading the caller's token",
            lambda p: edit(
                api / "app/items/service.py",
                "        return repository.list_all(self.session)\n",
                "        return repository.list_all(self.session)\n\n\n"
                "def relay(principal: Principal) -> str | None:\n    return principal.inbound_token\n",
            ),
            ["uv", "run", "pytest", "-q", "-p", "no:cacheprovider", "tests/rules/test_oidc_rules.py"],
            "GR-AUTH-007",
        ),
        Mutation(
            "a client secret in an OIDC upstream's entry",
            lambda p: edit(
                p / "contracts/upstreams.yaml",
                "    audience: api://ledger\n",
                "    audience: api://ledger\n    secrets: {client-secret: LEDGER_CLIENT_SECRET}\n",
            ),
            ["python3", "scripts/ci/check_upstreams.py"],
            "GR-AUTH-008",
            cwd=".",
        ),
        Mutation(
            "a required role missing from the IdP manifest",
            lambda p: edit(
                p / "contracts/idp.yaml",
                "  - name: Item.Author\n    description: Creates items.\n    members: [users]\n",
                "",
            ),
            ["uv", "run", "pytest", "-q", "-p", "no:cacheprovider", "tests/test_idp_manifest.py"],
            "role Item.Author is required by the API but not declared",
        ),
        Mutation(
            "a wrong vector case",
            lambda p: edit(
                p / "tests/vectors/share.json",
                '"input": "12.3456", "valid": false, "errorCode": "share-format" }',
                '"input": "12.3456", "valid": true }',
            ),
            ["uv", "run", "pytest", "tests/test_invariants.py"],
            'case "four decimals": expected valid, got invalid with "share-format"',
        ),
        Mutation(  # the vector of a planned operation waits for its entry only while it is planned
            "a built operation whose vector has no registry entry",
            lambda p: edit(p / "contracts/openapi.yaml", "      x-planned: T-2\n", ""),
            ["uv", "run", "pytest", "tests/test_invariants.py"],
            'tests/vectors/note.json: no entry "note" in app/invariants.py',
        ),
    ]


def workflow_step(workflow: str, name: str) -> str:
    """The `run: |` script of the step named `name` in a workflow's text (standard library, no YAML)."""
    lines = workflow.splitlines()
    start = next((i for i, line in enumerate(lines) if line.strip() == f"- name: {name}"), None)
    if start is None:
        raise ValueError(f"the workflow has no step {name!r}")
    keys = len(lines[start]) - len(lines[start].lstrip()) + 2  # the indentation of the step's keys
    for index in range(start + 1, len(lines)):
        line = lines[index]
        depth = len(line) - len(line.lstrip())
        if line.strip() and depth < keys:
            break
        if depth == keys and line.strip() == "run: |":
            body: list[str] = []
            for inner in lines[index + 1 :]:
                if inner.strip() and len(inner) - len(inner.lstrip()) <= keys:
                    break
                body.append(inner)
            return textwrap.dedent("\n".join(body)).strip("\n") + "\n"
    raise ValueError(f"the step {name!r} has no `run: |` block")


def blob(product: Path) -> list[str]:
    """The Blob emulator's opt-in (core T-74): the workflow step on both locks, then a put, read and delete."""
    api = product / "api"
    script = workflow_step((product / ".github/workflows/fastapi.yml").read_text(encoding="utf-8"), BLOB_STEP)
    failures: list[str] = []
    with tempfile.TemporaryDirectory() as temp:
        github_env = Path(temp) / "github_env"
        github_env.touch()

        def step() -> subprocess.CompletedProcess[str]:
            return run(["bash", "-e", "-c", script], api, {"GITHUB_ENV": str(github_env)})

        def running() -> bool:
            return bool(run(["docker", "compose", "-f", "compose.yaml", "ps", "-q", "azurite"], api).stdout.strip())

        result = step()
        if result.returncode or github_env.read_text(encoding="utf-8") or running():
            failures.append(f"blob: the template's lock started the emulator or failed:\n{result.stdout}{result.stderr}")
        added = run(["uv", "add", "--quiet", BLOB_SDK], api)
        if added.returncode:
            return [*failures, f"blob: uv add {BLOB_SDK}:\n{added.stdout}{added.stderr}"]
        (api / "tests" / "test_blob_golden.py").write_text(BLOB_TEST, encoding="utf-8")
        result = step()
        env = dict(
            line.split("=", 1) for line in github_env.read_text(encoding="utf-8").splitlines() if "=" in line
        )
        if result.returncode or not running() or env.get("BLOB_CONNECTION_STRING") != "UseDevelopmentStorage=true":
            failures.append(f"blob: the step did not start the emulator for a lock with {BLOB_SDK}:\n{result.stdout}{result.stderr}")
            return failures
        test = run(["uv", "run", "pytest", "-m", "db and not contract", "tests/test_blob_golden.py"], api, env)
        if test.returncode or "1 passed" not in test.stdout:
            failures.append(f"blob: put, read and delete on the emulator:\n{test.stdout}{test.stderr}")
    return failures


def eval_fixtures(product: Path) -> list[str]:
    """Check each af-fastapi eval fixture's model, schema.sql, package and diagrams (core US-32)."""
    config = str(product / ".factory" / "factory.yaml")
    failures: list[str] = []
    for model in sorted(EVAL_FIXTURES.glob("*/docs/data-model.md")):
        fixture = model.parents[1]
        before = len(failures)
        for script, args in (
            ("data_model_ddl.py", ["--config", config]),
            ("data_model_package.py", ["--config", config]),
            ("data_model_diagram.py", []),
        ):
            result = run(["python3", str(CORE / "scripts" / script), "--check", *args], fixture)
            if result.returncode:
                failures.append(f"eval fixture {fixture.name}, {script}:\n{result.stdout}{result.stderr}")
        print(f"golden eval fixture {fixture.name}: {'FAILED' if len(failures) > before else 'ok'}")
    return failures


def overlay(product: Path) -> None:
    for part in OVERLAY:
        shutil.copytree(GOLDEN / part, product / part, dirs_exist_ok=True)
    config = product / ".factory" / "factory.yaml"
    text = config.read_text(encoding="utf-8")
    if not any(line.startswith("data-model:") for line in text.splitlines()):
        config.write_text(text.rstrip("\n") + "\n" + DATA_MODEL, encoding="utf-8")
    env_file = product / "api/.env"
    if not env_file.exists():
        shutil.copy(product / "api/.env.example", env_file)


def snapshot(product: Path) -> None:
    """A git commit of the slice: the base of gate 2 and the canon check, and the restore point."""
    if not (product / ".git").exists():
        run(["git", "init", "-q", "-b", "develop"], product)
    run(["git", "add", "-A"], product)
    run(
        ["git", "commit", "-q", "--allow-empty", "-m", "chore: #1 golden slice"],
        product,
    )


def restore(product: Path, committed: bool) -> None:
    if committed:
        run(["git", "reset", "-q", "--hard", "HEAD~1"], product)
    run(["git", "checkout", "-q", "--", "."], product)
    run(
        [
            "git",
            "clean",
            "-q",
            "-fd",
            "--",
            "api/migrations",
            "api/app",
            "contracts",
            "docs",
            "tests",
        ],
        product,
    )


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in {"run", "overlay"}:
        print(__doc__.split("\n\n")[0], file=sys.stderr)
        print("usage: golden.py run|overlay <product>", file=sys.stderr)
        return 64
    product = Path(argv[1]).resolve()
    if argv[0] == "overlay":  # the base of af-fastapi's evals: the slice, committed
        overlay(product)
        snapshot(product)
        return 0
    api = product / "api"
    overlay(product)
    snapshot(product)
    compose = ["docker", "compose", "-f", "compose.yaml"]
    failures: list[str] = []
    up = run([*compose, "up", "-d", "--wait", "db"], api)
    if up.returncode:
        print(up.stdout + up.stderr, file=sys.stderr)
        return 1
    try:
        run(["uv", "sync", "--locked"], api)
        for name, command in CHECKS:
            result = run(command, product if name in AT_ROOT else api)
            mark = "ok" if result.returncode == 0 else "FAILED"
            print(f"golden {name}: {mark}")
            if result.returncode:
                failures.append(f"{name}:\n{result.stdout}\n{result.stderr}")
        failures.extend(eval_fixtures(product))
        for mutation in mutations(product):
            mutation.apply(product)
            if mutation.commit:
                run(["git", "commit", "-q", "-am", "chore: #1 mutation"], product)
            result = run(mutation.command, product / mutation.cwd)
            output = result.stdout + result.stderr
            caught = result.returncode != 0 and mutation.expected in output
            print(f"mutation {mutation.name}: {'caught' if caught else 'NOT CAUGHT'}")
            if not caught:
                failures.append(
                    f"mutation {mutation.name!r}: exit {result.returncode}, expected {mutation.expected!r}:\n{output}"
                )
            for name, command in CHECKS:
                if name not in CHEAP:
                    continue
                other = run(command, api)
                if (other.returncode != 0) != (name in mutation.breaks):
                    want = "fail" if name in mutation.breaks else "pass"
                    failures.append(
                        f"mutation {mutation.name!r}: {name} should {want}:\n{other.stdout}\n{other.stderr}"
                    )
            restore(product, mutation.commit)
        try:
            found = blob(product)
        finally:  # the slice as it was: the template's lock, no Blob test
            restore(product, committed=False)
            (api / "tests" / "test_blob_golden.py").unlink(missing_ok=True)
        print(f"golden blob emulator: {'FAILED' if found else 'ok'}")
        failures.extend(found)
    finally:
        run([*compose, "--profile", "blob", "down", "--volumes"], api)
        run(["docker", "image", "rm", "--force", IMAGE, STALE], api)
    for failure in failures:
        print(f"error: {failure}", file=sys.stderr)
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
