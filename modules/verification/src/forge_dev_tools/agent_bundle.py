"""Generate the standalone, output-first developer documentation bundle."""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from typing import Any
from urllib.parse import quote

from forge_dev_tools.developer_context import (
    checkout_identity,
    context_from_inventory,
    load_context_inventory,
)
from forge_dev_tools.test_catalog import build_test_catalog


def main() -> None:
    """Build structured context for direct reading, not a required agent command."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps(build_bundle(args.root, args.out), indent=2))


def build_bundle(root: Path, output: Path) -> dict[str, Any]:
    """Build one revision-pinned bundle in an empty output directory."""
    root, output = root.resolve(), output.resolve()
    identity = checkout_identity(root)
    if identity["dirty"] or not identity.get("repository_url"):
        raise ValueError("Bundle requires a clean GitHub source checkout")
    if output.is_relative_to(root) and not output.is_relative_to(root / "build"):
        raise ValueError("Bundle output must be outside source or under build/")
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError("Bundle output must be empty")
    inventory = load_context_inventory(root)
    files, manifest = render_bundle(root, inventory, identity)
    if checkout_identity(root) != identity:
        raise RuntimeError("Checkout identity changed while generating bundle")
    for relative, content in sorted(files.items()):
        destination = output / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(content, encoding="utf-8")
    return manifest


def render_bundle(
    root: Path,
    inventory: tuple[list[dict[str, Any]], dict[str, Any], list[dict[str, Any]]],
    identity: dict[str, Any],
) -> tuple[dict[str, str], dict[str, Any]]:
    """Render a navigable source-only reading surface from one inventory."""
    api, specs, tests = inventory
    files: dict[str, str] = {}
    groups: dict[str, list[str]] = defaultdict(list)
    test_topics: dict[str, list[str]] = defaultdict(list)
    topics: dict[str, Any] = {}
    source = identity["repository_url"] + "/blob/" + identity["source_sha"]
    source_index: dict[str, dict[str, list[int]]] = {}
    revision = {
        "schema": 1,
        "kind": "source-only",
        "source_sha": identity["source_sha"],
        "step": identity["step"],
        "repository_url": identity["repository_url"],
    }
    modules = build_test_catalog(root, tests)
    formal: dict[str, dict[str, Any]] = {}
    verification = {row["id"]: row for row in specs["verifications"]}
    for slug, module in modules.items():
        for row in module["definitions"]:
            if row["logical_id"]:
                formal[row["logical_id"]] = {
                    "module": slug,
                    "record": _test_record(module["source"]),
                    "function": row["function"],
                    "purpose": row["purpose"],
                    "scope": row["scope"],
                    "owner": row["owner"],
                }
                if not row["purpose"] and row["scenario"].get("then"):
                    formal[row["logical_id"]]["expected"] = row["scenario"]["then"]
    for identifier in sorted({row["id"] for row in api}):
        group, path = _topic_path(identifier)
        groups[group].append(identifier)
        context = context_from_inventory(
            root, identifier, inventory, identity, source_index=source_index
        )
        for test in context["tests"]:
            test_topics[test["id"]].append(identifier)
            details = formal[test["id"]]
            test.update(
                {key: value for key, value in details.items() if key != "module"}
            )
        topics[identifier] = _human_topic(context, source)
        record = {
            **revision,
            "topic": identifier,
            **{
                key: value
                for key, value in context.items()
                if key not in {"revision", "query", "reading", "evidence"}
            },
        }
        _write_feature(files, path, record)
    for group, identifiers in sorted(groups.items()):
        files[f"api/{group}/index.json"] = _json(
            {
                **revision,
                "topics": {
                    identifier: {
                        "purpose": topics[identifier]["summary"],
                        "record": _topic_path(identifier)[1],
                    }
                    for identifier in identifiers
                },
            }
        )
    for module in modules.values():
        for row in module["definitions"]:
            row["topics"] = test_topics.get(row["logical_id"], [])
        refs = {ref for row in module["definitions"] for ref in row["verifies"]}
        module["verification"] = {ref: verification[ref] for ref in sorted(refs)}
        files[_test_record(module["source"])] = _json({**revision, **module})
    _test_indexes(files, revision, modules, formal)
    guides = _guides(root, source)
    for guide in guides.values():
        files[guide["record"]] = guide["markdown"]
    files["index.md"] = _index(identity)
    manifest = {
        **revision,
        "topics": len(topics),
        "declared_tests": len(tests),
        "test_modules": len(modules),
        "test_definitions": sum(len(m["definitions"]) for m in modules.values()),
    }
    files["manifest.json"] = _json(manifest)
    files["index.json"] = _json(
        {
            **manifest,
            "instructions": [
                "Paths are relative to agent/ unless identified as source paths.",
                "Check source_sha against the active checkout before editing.",
                "If new to Forge, read fundamentals then architecture orientation.",
                "Select the development workflow before looking up reference records.",
                "For a known feature or test, jump to its record when appropriate.",
                "An overview includes all mapped test IDs; follow details_record for full criteria.",
                "Read only the relevant test module when more detail is needed.",
                "Known TEST IDs for source declarations use tests/ids/<first segment after TEST->.json in lowercase.",
                "Known source modules use tests/modules/<repository path without .py>.json.",
                "Static declarations and assertions are not observed test outcomes.",
                "Unmapped tests and indirect dependencies require source inspection.",
            ],
            "categories": {
                group: f"api/{group}/index.json" for group in sorted(groups)
            },
            "test_index": "tests/index.json",
            "fundamentals": "fundamentals/index.md",
            "architecture": "architecture/index.md",
            "workflow": "workflows/index.md",
            "qualification": {
                "branch": "build/dev",
                "manifest": f"{identity['step']}/manifest.json",
                "verification": f"{identity['step']}/tests/verification.json",
                "rule": "Require matching source_sha and source_clean; otherwise historical only.",
            },
        }
    )
    if len({topic["slug"] for topic in topics.values()}) != len(topics):
        raise ValueError("Duplicate developer topic route")
    developer = {
        **manifest,
        "topics": topics,
        "groups": groups,
        "tests": {
            test["id"]: {
                **_linked(test, source),
                **formal[test["id"]],
                "topics": test_topics.get(test["id"], []),
            }
            for test in tests
        },
        "test_modules": modules,
        "architecture": _architecture_links(root, source),
        "guides": guides,
    }
    files["developer-data.json"] = _json(developer)
    _check_navigation(files)
    _check_json_navigation(files)
    return files, manifest


def _write_feature(files: dict[str, str], path: str, record: dict[str, Any]) -> None:
    """Keep broad family contexts optional without dropping mapped identities."""
    full = {**record, "view": "full"}
    content = _json(full)
    # A byte heuristic for large task neighborhoods, not a model token limit.
    if len(content.encode("utf-8")) <= 16 * 1024:
        files[path] = content
        return
    detail = path.removesuffix(".json") + ".details.json"
    summary = {
        **record,
        "view": "overview",
        "details_record": detail,
        "api": [row for row in record["api"] if row["id"] == record["topic"]],
        "related_api": [
            {"id": row["id"], "record": _topic_path(row["id"])[1]}
            for row in record["api"]
            if row["id"] != record["topic"]
        ],
        "verifications": [
            {key: value for key, value in row.items() if key != "criteria"}
            for row in record["verifications"]
        ],
        "tests": [
            {
                key: value
                for key, value in row.items()
                if key not in {"source", "function", "line"}
            }
            for row in record["tests"]
        ],
    }
    compact = _json(summary)
    if len(compact.encode("utf-8")) >= len(content.encode("utf-8")) * 0.8:
        files[path] = content
        return
    files[detail] = content
    files[path] = compact


def _test_record(source: str) -> str:
    return "tests/modules/" + source.removesuffix(".py") + ".json"


def _test_indexes(
    files: dict[str, str],
    revision: dict[str, Any],
    modules: dict[str, dict[str, Any]],
    formal: dict[str, dict[str, Any]],
) -> None:
    groups: dict[str, dict[str, Any]] = defaultdict(dict)
    prefixes: dict[str, dict[str, Any]] = defaultdict(dict)
    for module in modules.values():
        source = module["source"]
        parts = Path(source).parts
        group = f"tooling-{parts[1]}" if parts[0] == "modules" else parts[1]
        groups[group][source] = {
            "record": _test_record(source),
            "definitions": len(module["definitions"]),
        }
    for identifier, row in sorted(formal.items()):
        prefix = identifier.split("-")[1].lower()
        prefixes[prefix][identifier] = {
            "record": row["record"],
            "function": row["function"],
        }
    group_paths = {}
    prefix_paths = {}
    for group, rows in sorted(groups.items()):
        path = f"tests/catalog/{group}.json"
        files[path] = _json({**revision, "modules": rows})
        group_paths[group] = path
    for prefix, rows in sorted(prefixes.items()):
        path = f"tests/ids/{prefix}.json"
        files[path] = _json({**revision, "logical_ids": rows})
        prefix_paths[prefix] = path
    files["tests/index.json"] = _json(
        {
            **revision,
            "coverage": "Static definitions, not pytest collection or observed results.",
            "groups": group_paths,
            "logical_prefixes": prefix_paths,
            "source_record": "tests/modules/<repository path without .py>.json",
        }
    )


def _json(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n"


def _index(identity: dict[str, Any]) -> str:
    return _text(
        [
            "# Forge developer context",
            "",
            f"Source revision: `{identity['source_sha']}` ({identity['step']})",
            "",
            "Agents: start with [index.json](index.json).",
            "New to Forge? Read [fundamentals](fundamentals/index.md), then "
            "[architecture](architecture/index.md).",
            "Choose the [developer workflow](workflows/index.md), then "
            "read the relevant feature JSON and test modules as needed.",
            "For a known ID: [Box](api/primitives3d/box.json).",
            "For a test ID or source path: [test index](tests/index.json).",
            "Use the [development workflow](workflows/index.md) and "
            "[architecture](architecture/index.md) for rationale.",
            "",
            "Generated source context is not qualification evidence.",
            "Edit the authoritative source, never this bundle.",
        ]
    )


def _guides(root: Path, source: str) -> dict[str, dict[str, str]]:
    """Project authored guidance with exact source links for both readers."""
    records = {
        "fundamentals": ("fundamentals.md", "fundamentals/index.md"),
        "architecture": ("orientation.md", "architecture/index.md"),
        "workflow": ("development.md", "workflows/index.md"),
    }
    guides = {}
    for key, (name, record) in records.items():
        path = root / "docs/dhf/architecture" / name
        authored = path.read_text(encoding="utf-8")
        title = authored.splitlines()[0].removeprefix("# ")
        guides[key] = {
            "title": title,
            "record": record,
            "source_link": _source_link(source, path.relative_to(root).as_posix()),
            "markdown": _pin_guide_links(root, path, source, authored),
        }
    return guides


def _pin_guide_links(root: Path, path: Path, source: str, text: str) -> str:
    """Reject missing authored links; resolve them at the exact source SHA."""

    def pin(match: re.Match[str]) -> str:
        target = match.group(1)
        if "://" in target or target.startswith("#"):
            return match.group(0)
        relative, separator, fragment = target.partition("#")
        destination = (path.parent / relative).resolve()
        if not destination.is_relative_to(root) or not destination.exists():
            raise ValueError(f"Missing authored guide link: {path} -> {target}")
        base = source if destination.is_file() else source.replace("/blob/", "/tree/")
        link = _source_link(base, destination.relative_to(root).as_posix())
        return "](" + link + separator + fragment + ")"

    return re.sub(r"\]\(([^)]+)\)", pin, text)


def _human_topic(context: dict[str, Any], source: str) -> dict[str, Any]:
    """Curate the same selected records for human task pages."""
    identifier = context["query"]
    operations = [row for row in context["api"] if row["id"] == identifier]
    primary = operations[0]
    return {
        "id": identifier,
        "slug": identifier.replace(".", "-"),
        "summary": primary["summary"],
        "syntax": primary.get("syntax", ""),
        "api": _linked(primary, source)["source_link"],
        "implementation": [
            _linked(item, source) if "source" in item else item
            for row in operations
            for item in row["implementation"]
        ],
        "examples": [
            {**example, "source_link": _source_link(source, example["file"])}
            for row in operations
            for example in row["examples"]
            if "file" in example
        ],
        "requirements": [_linked(row, source) for row in context["requirements"]],
        "specifications": [_linked(row, source) for row in context["specifications"]],
        "backends": [_linked(row, source) for row in context["backends"]],
        "verifications": [_linked(row, source) for row in context["verifications"]],
        "tests": [row["id"] for row in context["tests"]],
        "warnings": context["warnings"],
    }


def _linked(record: dict[str, Any], source: str) -> dict[str, Any]:
    return {
        **record,
        "source_link": _source_link(source, record["source"], record.get("line")),
    }


def _architecture_links(root: Path, source: str) -> list[dict[str, str]]:
    paths = sorted((root / "docs/dhf/architecture").glob("*.md"))
    paths.extend(
        root / name
        for name in ("design-log.md", "docs/dhf/risks/design-impact.md")
        if (root / name).is_file()
    )
    return [
        {
            "title": path.stem.replace("-", " ").title(),
            "source_link": _source_link(source, path.relative_to(root).as_posix()),
        }
        for path in paths
    ]


def _topic_path(identifier: str) -> tuple[str, str]:
    if not re.fullmatch(r"[a-zA-Z0-9_-]+(?:\.[a-zA-Z0-9_-]+)+", identifier):
        raise ValueError(f"Invalid public topic ID: {identifier}")
    group, name = identifier.split(".", 1)
    if name == "index":
        raise ValueError(f"Reserved public topic ID: {identifier}")
    return group, f"api/{group}/{name}.json"


def _source_link(source: str, path: str, line: int | None = None) -> str:
    return source + "/" + quote(path, safe="/") + (f"#L{line}" if line else "")


def _text(lines: list[str]) -> str:
    return "\n".join(lines).rstrip() + "\n"


def _check_navigation(files: dict[str, str]) -> None:
    """Reject dangling generated local Markdown navigation targets."""
    from posixpath import normpath

    for name, content in files.items():
        if not name.endswith(".md"):
            continue
        for target in re.findall(r"\]\(([^)]+\.(?:md|json))\)", content):
            if "://" in target:
                continue
            resolved = normpath(str(Path(name).parent / target))
            if resolved not in files:
                raise ValueError(f"Missing generated link: {name} -> {target}")


def _check_json_navigation(files: dict[str, str]) -> None:
    """Check root-relative machine-readable record targets."""
    root = json.loads(files["index.json"])
    targets = [
        *root["categories"].values(),
        root["test_index"],
        root["fundamentals"],
        root["architecture"],
        root["workflow"],
    ]
    for path in list(root["categories"].values()):
        targets.extend(
            row["record"] for row in json.loads(files[path])["topics"].values()
        )
    tests = json.loads(files[root["test_index"]])
    for group, key in (("logical_prefixes", "logical_ids"), ("groups", "modules")):
        for path in tests[group].values():
            targets.append(path)
            targets.extend(
                row["record"] for row in json.loads(files[path])[key].values()
            )
    for name in list(targets):
        if name.startswith("api/") and not name.endswith("/index.json"):
            feature = json.loads(files[name])
            targets.extend(row["record"] for row in feature["tests"])
            targets.extend(row["record"] for row in feature.get("related_api", []))
            if detail := feature.get("details_record"):
                targets.append(detail)
                full = json.loads(files[detail])
                for key in ("tests", "verifications", "specifications", "backends"):
                    if {r["id"] for r in feature[key]} != {r["id"] for r in full[key]}:
                        raise ValueError(f"Overview loses mapped {key}: {name}")
    if missing := set(targets) - files.keys():
        raise ValueError(f"Missing generated JSON records: {sorted(missing)}")


if __name__ == "__main__":
    main()
