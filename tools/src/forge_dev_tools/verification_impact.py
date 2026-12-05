"""Read-only, source-bound impact queries over existing specification evidence."""

import argparse
import json
import re
from collections import defaultdict, deque
from pathlib import Path, PurePosixPath
from typing import Any


def analyze_impact(
    evidence: Path, identifiers: list[str], sources: list[str]
) -> dict[str, Any]:
    """Return explicit and advisory related IDs; never authorize test selection."""
    manifest = _read(evidence / "manifest.json")
    modeling = _read(evidence / "docs/modeling.json")
    specs = _read(evidence / "docs/specifications.json")
    step = manifest.get("step")
    source = manifest.get("source_sha")
    if not isinstance(source, str) or not re.fullmatch(r"[a-f0-9]{40}", source):
        raise ValueError("Missing exact manifest source revision")
    if not isinstance(step, str) or not re.fullmatch(r"step[0-9]{4}", step):
        raise ValueError("Invalid manifest step")
    for item in (modeling, specs):
        if (
            item.get("schema") != 1
            or item.get("step") != step
            or item.get("source_sha", source) != source
        ):
            raise ValueError("Incompatible specification or API evidence")
    path = evidence / "tests/verification.json"
    report = _read(path) if path.is_file() else None
    if report is not None and (
        report.get("schema") != 1
        or report.get("step") != step
        or report.get("source_sha") != source
    ):
        raise ValueError("Stale or incompatible verification evidence")
    nodes: dict[str, dict[str, Any]] = {}
    paths: dict[str, set[str]] = defaultdict(set)
    edges: list[tuple[str, str, str]] = []

    def node(identifier: str, kind: str, files: list[str]) -> None:
        if identifier in nodes:
            raise ValueError(f"Duplicate impact identity: {identifier}")
        nodes[identifier] = {"id": identifier, "kind": kind, "sources": files}
        for filename in files:
            paths[_source_path(filename)].add(identifier)

    for operation in modeling["operations"]:
        files = sorted({item["source"] for item in operation.get("implementation", [])})
        node(operation["id"], "api", files)
    for entry in modeling.get("geometry_types", []):
        node(entry["concept"], "geometry", [entry["source"]])
    for family in specs["families"]:
        for clause in family["specifications"]:
            identifier = clause["id"]
            node(identifier, "functional", [family["source"]])
            for requirement in clause.get("refines", []):
                if requirement not in nodes:
                    requirement_path = (
                        "docs/dhf/requirements/README.md"
                        if family["source"].startswith("docs/dhf/")
                        else "docs/requirements.md"
                    )
                    node(requirement, "requirement", [requirement_path])
                edges.append((requirement, identifier, "refines"))
            for api in family["api"]:
                # Family membership is an advisory association, not an
                # independently asserted clause-to-operation dependency.
                edges.extend(
                    [
                        (api, identifier, "family_association"),
                        (identifier, api, "family_association"),
                    ]
                )
    for clause in specs["backends"]:
        node(clause["id"], "backend", [clause["source"]])
        edges.extend(
            (target, clause["id"], "realizes") for target in clause["realizes"]
        )
    for verification in specs["verifications"]:
        node(verification["id"], "verification", [verification["source"]])
        edges.extend(
            (target, verification["id"], "verifies")
            for target in verification["verifies"]
        )
    tests = report["tests"] if report is not None else []
    for test in tests:
        node(test["id"], "test", [test["source"]])
        edges.extend((target, test["id"], "verifies") for target in test["verifies"])
    for origin, target, _ in edges:
        if origin not in nodes or target not in nodes:
            raise ValueError(f"Unknown impact relationship: {origin} -> {target}")

    normalized = {_source_path(path) for path in sources}
    seeds = set(identifiers) & nodes.keys()
    for filename in normalized:
        seeds.update(paths.get(filename, set()))
    explicit = _walk(seeds, edges, advisory=False)
    related = _walk(seeds, edges, advisory=True)
    return {
        "schema": 1,
        "step": step,
        "source_sha": source,
        "advisory_only": True,
        "selection_authorized": False,
        "evidence_state": (
            "unavailable"
            if report is None
            else "diagnostic"
            if report["exploratory"] or not report["source_clean"]
            else "observed"
        ),
        "seed_ids": sorted(seeds),
        "unmapped_ids": sorted(set(identifiers) - nodes.keys()),
        "unmapped_sources": sorted(normalized - paths.keys()),
        "explicit": [nodes[key] for key in sorted(explicit)],
        "family_advisory": [nodes[key] for key in sorted(related - explicit)],
        "relationships": [
            {"from": origin, "to": target, "relation": relation}
            for origin, target, relation in sorted(set(edges))
            if origin in related and target in related
        ],
        "tests": [
            {
                **test,
                "relationship": (
                    "explicit" if test["id"] in explicit else "family_advisory"
                ),
            }
            for test in sorted(tests, key=lambda row: row["id"])
            if test["id"] in related
        ],
        "limitations": [
            "Family-level API links are advisory, not clause-level proof.",
            "Unmapped files or IDs do not establish lack of impact.",
            "Backend implementation dependency closure is not modeled.",
            "Observed test outcomes are not complete specification coverage.",
        ],
    }


def main() -> None:
    """Print an advisory JSON report from a retained step evidence directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--evidence", type=Path, required=True)
    parser.add_argument("--id", action="append", default=[])
    parser.add_argument("--source", action="append", default=[])
    args = parser.parse_args()
    if not args.id and not args.source:
        parser.error("Provide at least one --id or --source")
    result = analyze_impact(args.evidence, args.id, args.source)
    print(json.dumps(result, indent=2))


def _walk(
    seeds: set[str], edges: list[tuple[str, str, str]], *, advisory: bool
) -> set[str]:
    adjacency: dict[str, set[str]] = defaultdict(set)
    for origin, target, relation in edges:
        if advisory or relation != "family_association":
            adjacency[origin].add(target)
    found = set(seeds)
    queue = deque(sorted(seeds))
    while queue:
        for target in sorted(adjacency[queue.popleft()] - found):
            found.add(target)
            queue.append(target)
    return found


def _source_path(value: str) -> str:
    path = PurePosixPath(value)
    if (
        path.is_absolute()
        or not path.parts
        or ".." in path.parts
        or "\\" in value
        or path.as_posix() != value
    ):
        raise ValueError(f"Expected exact repository-relative path: {value}")
    return value


def _read(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Invalid evidence document: {path}")
    return value


if __name__ == "__main__":
    main()
