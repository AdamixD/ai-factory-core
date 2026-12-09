"""The runner proves itself on fixtures (ai-factory-core FR-29, like the web's
`src/test/vectors.test.ts`): it fails on a wrong validity, a wrong error code, a malformed file, a
message instead of a code and a parity break, and passes on a correct file and on no files.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from pydantic import TypeAdapter

from app.core.decimals import Percent3
from app.core.invariants import Check, Invalid, Valid, pydantic_check
from tests.vectors import (
    SCHEMA,
    Files,
    NotJson,
    describe,
    load_canon,
    load_files,
    load_schema,
    planned_invariants,
    vector_failures,
    waiting,
)

CODES = {"decimal_string_pattern": "share-format", "decimal_string_type": "share-type"}
REGISTRY: dict[str, Check] = {"share": pydantic_check(TypeAdapter(Percent3), CODES)}

VALID = {"name": "three decimals", "input": "12.345", "valid": True}
TOO_PRECISE = {"name": "four decimals", "input": "12.3456", "valid": False, "errorCode": "share-format"}
NUMBER = {"name": "a JSON number", "input": 12.5, "valid": False, "errorCode": "share-type"}
FILE = "tests/vectors/share.json"

type Run = Callable[..., list[str]]


def share(*cases: dict[str, Any]) -> dict[str, Any]:
    return {"invariant": "share", "rules": ["BR-01"], "cases": list(cases)}


@pytest.fixture(scope="module")
def schema() -> dict[str, Any]:
    loaded = load_schema()
    if loaded is None:
        pytest.fail(f"{SCHEMA} is missing: restore it with factory init or product sync")
    return loaded


@pytest.fixture
def failures(schema: dict[str, Any]) -> Run:
    def run(
        files: Files, registry: dict[str, Check] = REGISTRY, planned: frozenset[str] = frozenset()
    ) -> list[str]:
        return [describe(failure) for failure in vector_failures(files, schema, registry, planned)]

    return run


def test_pydantic_check_maps_the_error_type_to_the_code() -> None:
    check = REGISTRY["share"]
    assert check("100") == Valid()
    assert check("12.3456") == Invalid("share-format")
    assert check(12.5) == Invalid("share-type")


def test_pydantic_check_raises_on_an_unmapped_error_type() -> None:
    with pytest.raises(LookupError, match="decimal_string_pattern"):
        pydantic_check(TypeAdapter(Percent3), {})("12.3456")


def test_passes_a_correct_file(failures: Run) -> None:
    assert failures({FILE: share(VALID, TOO_PRECISE, NUMBER)}) == []


def test_passes_with_no_vector_files_and_an_empty_registry(failures: Run) -> None:
    assert failures({}, {}) == []


def test_fails_on_a_wrong_validity(failures: Run) -> None:
    assert failures({FILE: share(VALID | {"input": "100.5"}, TOO_PRECISE)}) == [
        'tests/vectors/share.json \N{EN DASH} case "three decimals": expected valid, got invalid with "share-format"'
    ]


def test_fails_on_a_wrong_error_code(failures: Run) -> None:
    assert failures({FILE: share(VALID, NUMBER | {"errorCode": "share-format"})}) == [
        'tests/vectors/share.json \N{EN DASH} case "a JSON number": expected invalid with "share-format", '
        'got invalid with "share-type"'
    ]


def test_fails_on_a_malformed_file_and_does_not_run_its_cases(failures: Run) -> None:
    result = failures({FILE: {"invariant": "share", "cases": [VALID | {"input": "100.5"}, TOO_PRECISE]}})
    assert (
        "tests/vectors/share.json: / 'rules' is a required property (invariant-vectors.schema.json)" in result
    )
    assert not any(", got " in line for line in result)  # no case ran


def test_fails_on_a_file_that_is_not_json(failures: Run, tmp_path: Path) -> None:
    (tmp_path / "tests/vectors").mkdir(parents=True)
    (tmp_path / "tests/vectors/share.json").write_text("{", encoding="utf-8")
    files = load_files(tmp_path)
    assert isinstance(files[FILE], NotJson)
    assert failures(files)[0].startswith("tests/vectors/share.json: not valid JSON")


def test_fails_on_an_error_code_on_a_valid_case(failures: Run) -> None:
    result = failures({FILE: share(VALID | {"errorCode": "share-format"}, TOO_PRECISE)})
    assert any(line.startswith("tests/vectors/share.json: /cases/0 ") for line in result), result
    assert not any(", got " in line for line in result)  # no case ran


def test_fails_on_a_message_instead_of_a_code(failures: Run) -> None:
    message_only = {"name": "four decimals", "input": "12.3456", "valid": False, "message": "Too precise"}
    result = failures({FILE: share(VALID, message_only)})
    assert any(line.startswith("tests/vectors/share.json: /cases/1 ") for line in result), result
    assert any("'errorCode' is a required property" in line for line in result), result
    assert not any(", got " in line for line in result)  # no case ran


def test_fails_on_a_file_name_that_differs_from_the_invariant_and_a_duplicate_case(failures: Run) -> None:
    files = {"tests/vectors/share-range.json": share(VALID, TOO_PRECISE, TOO_PRECISE)}
    assert failures(files, {"share-range": REGISTRY["share"]}) == [
        'tests/vectors/share-range.json: invariant "share" differs from the file name "share-range"',
        'tests/vectors/share-range.json \N{EN DASH} case "four decimals": the case name appears twice',
    ]


def test_fails_on_a_file_without_an_entry_and_an_entry_without_a_file(failures: Run) -> None:
    assert failures({FILE: share(VALID, TOO_PRECISE)}, {"limit": REGISTRY["share"]}) == [
        'tests/vectors/share.json: no entry "share" in app/invariants.py',
        'tests/vectors/limit.json: app/invariants.py has the entry "limit" but the vector file does not exist',
    ]


def test_fails_when_a_check_returns_an_unknown_result(failures: Run) -> None:
    def odd(_value: object) -> Any:  # a check outside the CheckResult union
        return "valid"

    result = failures({FILE: share(VALID, TOO_PRECISE)}, {"share": odd})
    assert result == [
        'tests/vectors/share.json \N{EN DASH} case "three decimals": expected valid, '
        "got an unknown result ('valid')",
        'tests/vectors/share.json \N{EN DASH} case "four decimals": expected invalid with "share-format", '
        "got an unknown result ('valid')",
    ]


def test_fails_when_a_check_raises(failures: Run) -> None:
    unmapped = {"share": pydantic_check(TypeAdapter(Percent3), {})}
    result = failures({FILE: share(VALID, TOO_PRECISE)}, unmapped)
    assert len(result) == 1
    assert result[0].startswith(
        'tests/vectors/share.json \N{EN DASH} case "four decimals": expected invalid with "share-format", '
        "got an error (No error code for the Pydantic error type 'decimal_string_pattern'"
    )


def canon(*operations: tuple[str, str, dict[str, Any]], **schemas: dict[str, Any]) -> dict[str, Any]:
    """A canon with the given (method, path, operation) and component schemas."""
    paths: dict[str, dict[str, Any]] = {}
    for method, path, operation in operations:
        paths.setdefault(path, {})[method] = {"responses": {"200": {"description": "ok"}}, **operation}
    return {
        "openapi": "3.1.1",
        "info": {"title": "t", "version": "0.1.0"},
        "paths": paths,
        "components": {"schemas": schemas},
    }


def body(schema: str, **marker: str) -> dict[str, Any]:
    ref = {"$ref": f"#/components/schemas/{schema}"}
    return {"requestBody": {"content": {"application/json": {"schema": ref}}}, **marker}


def shares(*names: str) -> dict[str, Any]:
    return {"type": "object", "properties": {"sharePct": {"type": "string", "x-invariants": list(names)}}}


def test_an_invariant_only_planned_operations_reach_is_planned() -> None:
    document = canon(("post", "/v1/items", body("Item", **{"x-planned": "T-01"})), Item=shares("share"))
    assert planned_invariants(document) == {"share"}


def test_an_invariant_a_built_operation_reaches_is_not_planned() -> None:
    document = canon(
        ("post", "/v1/items", body("Item", **{"x-planned": "T-01"})),
        ("put", "/v1/items/{itemId}", body("Wrapper")),
        Item=shares("share"),
        Wrapper={"type": "object", "properties": {"item": {"$ref": "#/components/schemas/Item"}}},
    )
    assert planned_invariants(document) == set()


def test_an_invariant_inline_in_a_built_operation_or_on_no_operation_is_not_planned() -> None:
    inline = {"requestBody": {"content": {"application/json": {"schema": shares("share")}}}}
    assert planned_invariants(canon(("post", "/v1/items", inline))) == set()
    assert (
        planned_invariants(canon(("get", "/v1/items", {"x-planned": "T-01"}), Unused=shares("share")))
        == set()
    )
    assert planned_invariants(None) == set()


def test_a_planned_vector_needs_no_entry_but_its_format_still_counts(failures: Run) -> None:
    assert failures({FILE: share(VALID, TOO_PRECISE)}, {}, frozenset({"share"})) == []
    assert failures({FILE: share({"name": "bad", "input": "1"})}, {}, frozenset({"share"})) != []
    assert failures({}, REGISTRY, frozenset({"share"})) == [
        'tests/vectors/share.json: app/invariants.py has the entry "share" but the vector file does not exist'
    ]


def test_the_canon_is_read_from_the_product_root(tmp_path: Path) -> None:
    assert load_canon(tmp_path) is None
    (tmp_path / "contracts").mkdir()
    (tmp_path / "contracts" / "openapi.yaml").write_text("openapi: 3.1.1\npaths: {}\n", encoding="utf-8")
    assert load_canon(tmp_path) == {"openapi": "3.1.1", "paths": {}}


def test_the_files_that_wait_are_the_planned_ones_without_an_entry() -> None:
    files: Files = {FILE: share(VALID), "tests/vectors/limit.json": {}, "tests/vectors/note.json": {}}
    planned = {"share", "note", "limit"}
    assert waiting(files, {"limit": REGISTRY["share"]}, planned) == [
        "tests/vectors/note.json",
        "tests/vectors/share.json",
    ]
    assert waiting(files, {}, set()) == []
