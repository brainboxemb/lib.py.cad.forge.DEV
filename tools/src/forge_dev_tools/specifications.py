"""Load independently authored functional, backend and verification contracts."""

import json
import re
from pathlib import Path
from typing import Any

import yaml

from forge_dev_tools.layout import documentation_root, step_name


def generate_specifications(step: Path, output: Path, api_ids: set[str]) -> None:
    """Write independent versioned specification data beside the API evidence."""
    data = load_specifications(step, api_ids)
    target = output / "specifications.json"
    if data is None:
        target.unlink(missing_ok=True)
    else:
        target.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def load_specifications(step: Path, api_ids: set[str]) -> dict[str, Any] | None:
    """Read optional pilot contracts, rejecting invalid identities and links."""
    docs = documentation_root(step)
    root = docs / "specifications"
    functional = sorted(
        path
        for path in root.rglob("*.yml")
        if not path.is_relative_to(root / "backends")
    )
    backend = sorted((root / "backends").rglob("*.yml"))
    verification = sorted((docs / "verification").rglob("*.yml"))
    if not (functional or backend or verification):
        return None
    if not functional:
        raise ValueError("Specification sources require a functional family")

    requirements_path = docs / (
        "requirements/README.md" if docs.name == "dhf" else "requirements.md"
    )
    requirements = (
        set(
            re.findall(
                r"^\| (REQ-[0-9]+) \|",
                requirements_path.read_text(encoding="utf-8"),
                re.MULTILINE,
            )
        )
        if requirements_path.is_file()
        else set()
    )
    identifiers = set(api_ids) | requirements
    spec_ids: set[str] = set()
    backend_ids: set[str] = set()
    families = []
    backends = []
    verifications = []
    family_keys: set[str] = set()
    for path in functional:
        document = _document(path)
        key = path.relative_to(root).with_suffix("").as_posix()
        if key.split("/", 1)[0] == "verification-matrix":
            raise ValueError(f"Reserved specification family: {key}")
        if not re.fullmatch(r"[a-z0-9-]+(?:/[a-z0-9-]+)*", key):
            raise ValueError(f"Invalid specification family: {key}")
        if any(
            key.startswith(other + "/") or other.startswith(key + "/")
            for other in family_keys
        ):
            raise ValueError(f"Conflicting specification family: {key}")
        family_keys.add(key)
        refs = _links(document, "api", api_ids, required=False)
        clauses = _records(document, "specifications", "SPEC", identifiers)
        for clause in clauses:
            _statement(clause, "statement")
            _links(clause, "refines", requirements, required=False)
            spec_ids.add(clause["id"])
        guide = _guide(document, refs)
        families.append(
            {
                "key": key,
                "title": _statement(document, "title"),
                "source": path.relative_to(step).as_posix(),
                "api": refs,
                "specifications": clauses,
                **({"guide": guide} if guide else {}),
            }
        )
    for path in backend:
        document = _document(path)
        name = _statement(document, "backend")
        if not re.fullmatch(r"[a-z][a-z0-9-]*", name):
            raise ValueError(f"Invalid backend: {name}")
        for clause in _records(document, "specifications", "BKS", identifiers):
            _statement(clause, "statement")
            _links(clause, "realizes", spec_ids)
            backend_ids.add(clause["id"])
            backends.append(
                {
                    **clause,
                    "backend": name,
                    "source": path.relative_to(step).as_posix(),
                }
            )
    targets = api_ids | spec_ids | backend_ids
    for path in verification:
        document = _document(path)
        for record in _records(document, "verifications", "VER", identifiers):
            _links(record, "verifies", targets)
            _statement(record, "owner")
            _statement(record, "method")
            criteria = record.get("criteria")
            if (
                not isinstance(criteria, list)
                or not criteria
                or not all(
                    isinstance(value, str) and value.strip() for value in criteria
                )
            ):
                raise ValueError(f"Invalid criteria: {record['id']}")
            verifications.append(
                {**record, "source": path.relative_to(step).as_posix()}
            )
    return {
        "schema": 1,
        "step": step_name(step),
        "families": families,
        "backends": backends,
        "verifications": verifications,
    }


def _guide(document: dict[str, Any], api_ids: list[str]) -> dict[str, str]:
    """Optional reader-facing context, not a separate behavioral contract."""
    guide = document.get("guide", {})
    if not isinstance(guide, dict):
        raise ValueError("Invalid family guide")
    allowed = {
        "overview",
        "example_api",
        "example_title",
        "example_intro",
        "example_result",
    }
    if set(guide) - allowed:
        raise ValueError("Unknown family guide field")
    for key in guide:
        _statement(guide, key)
    if "example_api" in guide and guide["example_api"] not in api_ids:
        raise ValueError("Guide example API is not linked to its family")
    return guide


def _document(path: Path) -> dict[str, Any]:
    value = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Invalid specification document: {path}")
    return value


def _records(
    document: dict[str, Any], key: str, prefix: str, identifiers: set[str]
) -> list[dict[str, Any]]:
    records = document.get(key)
    if not isinstance(records, list) or not records:
        raise ValueError(f"Missing {key}")
    for record in records:
        if not isinstance(record, dict):
            raise ValueError(f"Invalid {key} entry")
        identifier = record.get("id")
        if not isinstance(identifier, str) or not re.fullmatch(
            rf"{prefix}-[A-Z0-9]+(?:-[A-Z0-9]+)*", identifier
        ):
            raise ValueError(f"Invalid {prefix} ID: {identifier}")
        if identifier in identifiers:
            raise ValueError(f"Duplicate ID: {identifier}")
        if "title" in record:
            _statement(record, "title")
        identifiers.add(identifier)
    return records


def _statement(record: dict[str, Any], key: str) -> str:
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing {key}: {record.get('id', 'document')}")
    return value


def _links(
    record: dict[str, Any],
    key: str,
    targets: set[str],
    *,
    required: bool = True,
) -> list[str]:
    value = record.get(key, [])
    if (
        not isinstance(value, list)
        or (required and not value)
        or not all(isinstance(item, str) for item in value)
        or len(set(value)) != len(value)
    ):
        raise ValueError(f"Invalid {key} links: {record.get('id', 'document')}")
    missing = set(value) - targets
    if missing:
        raise ValueError(f"Unknown {key} targets: {sorted(missing)}")
    return value
