"""A minimal OpenAPI 3.0 checker for the pinned Jira extract (spec 424 FR-012, FR-013).

`validate(document, schema, value)` checks a JSON value against a schema of the extract: local
`$ref`, `type` (with `nullable`), `properties`, `required`, `additionalProperties` (bool or
schema), `items`, `enum`, `allOf`, `oneOf`, `anyOf`, `maxLength` and `uniqueItems`. `format`,
`readOnly`, `writeOnly`, `xml` and descriptions are ignored. It returns the errors as
`<path>: <message>`; an empty list means valid.

`match(document, method, path)` finds the pinned operation of a request path.
Standard library only; used by the fake Jira and the contract test.
"""

from __future__ import annotations

import json
import re

TYPES = {
    "object": lambda v: isinstance(v, dict),
    "array": lambda v: isinstance(v, list),
    "string": lambda v: isinstance(v, str),
    "integer": lambda v: isinstance(v, int) and not isinstance(v, bool),
    "number": lambda v: isinstance(v, (int, float)) and not isinstance(v, bool),
    "boolean": lambda v: isinstance(v, bool),
}


def resolve(document: dict, schema: dict) -> dict:
    while isinstance(schema, dict) and "$ref" in schema:
        ref = schema["$ref"]
        if not ref.startswith("#/"):
            raise ValueError(f"not a local $ref: {ref}")
        node: object = document
        for part in ref[2:].split("/"):
            node = node[part]  # type: ignore[index]
        schema = node  # type: ignore[assignment]
    return schema


def validate(document: dict, schema: dict, value: object, path: str = "$") -> list[str]:
    schema = resolve(document, schema)
    if not isinstance(schema, dict) or not schema:
        return []
    if value is None:
        return [] if schema.get("nullable") else [f"{path}: null is not allowed"]
    errors: list[str] = []
    for part in schema.get("allOf", []):
        errors += validate(document, part, value, path)
    for key in ("oneOf", "anyOf"):
        if key in schema:
            passing = [part for part in schema[key] if not validate(document, part, value, path)]
            if not passing or (key == "oneOf" and len(passing) > 1):
                errors.append(f"{path}: matches {len(passing)} of the {key} schemas")
    kind = schema.get("type")
    if kind and not TYPES[kind](value):
        return errors + [f"{path}: expected {kind}, got {type(value).__name__}"]
    if "enum" in schema and value not in schema["enum"]:
        errors.append(f"{path}: {value!r} is not one of {schema['enum']}")
    if isinstance(value, str) and "maxLength" in schema and len(value) > schema["maxLength"]:
        errors.append(f"{path}: longer than {schema['maxLength']}")
    if isinstance(value, dict):
        properties = schema.get("properties", {})
        for name in schema.get("required", []):
            if name not in value:
                errors.append(f"{path}: missing required {name}")
        extra = schema.get("additionalProperties", True)
        for name, item in value.items():
            if name in properties:
                errors += validate(document, properties[name], item, f"{path}.{name}")
            elif extra is False and (properties or "type" in schema):
                errors.append(f"{path}: unexpected property {name}")
            elif isinstance(extra, dict):
                errors += validate(document, extra, item, f"{path}.{name}")
    if isinstance(value, list):
        if schema.get("uniqueItems"):
            seen = [json.dumps(item, sort_keys=True) for item in value]
            if len(seen) != len(set(seen)):
                errors.append(f"{path}: items are not unique")
        if "items" in schema:
            for index, item in enumerate(value):
                errors += validate(document, schema["items"], item, f"{path}[{index}]")
    return errors


def _pattern(template: str) -> re.Pattern:
    parts = re.split(r"(\{[^}]+\})", template)
    regex = "".join(f"(?P<{p[1:-1]}>[^/]+)" if p.startswith("{") else re.escape(p) for p in parts)
    return re.compile(regex + "$")


def match(document: dict, method: str, path: str) -> tuple[str, dict, dict] | None:
    """(path template, operation, path parameters) of a pinned operation, or None."""
    for template, item in document["paths"].items():
        found = _pattern(template).match(path)
        if found and method.lower() in item:
            return template, item[method.lower()], found.groupdict()
    return None


def parameters(document: dict, template: str, operation: dict) -> list[dict]:
    """The operation's parameters (path-level ones first), with `required` from `x-changes` too."""
    result = []
    for parameter in [*document["paths"][template].get("parameters", []), *operation.get("parameters", [])]:
        parameter = resolve(document, parameter)
        changed = any(change.get("type") == "required" for change in parameter.get("x-changes", []))
        result.append({**parameter, "required": bool(parameter.get("required")) or changed})
    return result


def request_schema(operation: dict) -> dict | None:
    body = operation.get("requestBody")
    return (body or {}).get("content", {}).get("application/json", {}).get("schema")


def response_schema(operation: dict, status: int) -> tuple[bool, dict | None]:
    """(the status is documented, its JSON schema or None)."""
    response = operation.get("responses", {}).get(str(status))
    if response is None:
        return False, None
    return True, response.get("content", {}).get("application/json", {}).get("schema")


def classic_scopes(operation: dict) -> list[str]:
    """The operation's current classic OAuth scopes (x-atlassian-oauth2-scopes, state Current)."""
    return [scope for entry in operation.get("x-atlassian-oauth2-scopes", [])
            if entry.get("state") == "Current" for scope in entry.get("scopes", [])]
