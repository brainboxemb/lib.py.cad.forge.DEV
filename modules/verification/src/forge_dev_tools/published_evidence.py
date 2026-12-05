"""Read published primary evidence without joining it to current declarations."""

import argparse
import json
import re
import subprocess
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path, PurePosixPath
from typing import Any

_GATES = ("static", "unit", "integration", "docs", "backend")


def main() -> None:
    """Preview a pinned build tree locally; never write remote refs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("."))
    parser.add_argument("--build-ref", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    root, output = args.root.resolve(), args.out.resolve()
    if output.exists():
        raise ValueError("Baseline preview output must not already exist")
    if output.is_relative_to(root) and not output.is_relative_to(root / "build"):
        raise ValueError("Use build/ or an external output directory")
    source = _git(root, "rev-parse", "HEAD")
    build = _git(root, "rev-parse", "--verify", args.build_ref + "^{commit}")
    paths = set(_git(root, "ls-tree", "-r", "--name-only", build).splitlines())
    output.mkdir(parents=True)
    index = write_baseline(
        output, paths, lambda path: _git(root, "show", f"{build}:{path}"), source
    )
    _write(output / "preview.json", {"build_sha": build, "context_source_sha": source})
    print(json.dumps({**index, "preview_build_sha": build}, indent=2))


def published_baseline(
    paths: set[str], read: Callable[[str], str], source: str
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Select the latest published manifest; fail closed on incompatible data."""
    index: dict[str, Any] = {
        "schema": 1,
        "kind": "published-primary-baseline",
        "context_source_sha": source,
        "status": "unavailable",
        "path_base": "root of the same build revision",
    }
    manifests = sorted(
        path for path in paths if re.fullmatch(r"step[0-9]{4}/manifest.json", path)
    )
    if not manifests:
        return {**index, "reason": "No published manifest"}, {}
    manifest_path = manifests[-1]
    step = manifest_path.split("/")[0]
    verification_path = f"{step}/tests/verification.json"
    if verification_path not in paths:
        return {**index, "reason": "No published verification inventory"}, {}
    try:
        manifest = json.loads(read(manifest_path))
        verification = json.loads(read(verification_path))
    except (ValueError, KeyError):
        return {**index, "reason": "Unreadable published evidence"}, {}
    if not isinstance(manifest, dict) or not isinstance(verification, dict):
        return {**index, "reason": "Invalid published evidence objects"}, {}
    revision = manifest.get("source_sha", "")
    if (
        not isinstance(revision, str)
        or not re.fullmatch(r"[a-f0-9]{40}", revision)
        or manifest.get("step") != step
        or manifest.get("branch") != "dev"
        or manifest.get("result") != "passed"
        or manifest.get("exploratory") is not False
        or manifest.get("native_scope") != "primary"
        or manifest.get("gates") != dict.fromkeys(_GATES, "passed")
        or verification.get("schema") != 1
        or verification.get("step") != step
        or verification.get("source_sha") != revision
        or verification.get("source_clean") is not True
        or verification.get("exploratory") is not False
        or verification.get("native_scope") != "primary"
        or not isinstance(verification.get("tests"), list)
    ):
        return {**index, "reason": "Incompatible published qualification"}, {}
    return {
        **index,
        "status": "available",
        "step": step,
        "source_sha": revision,
        "relationship": "exact-source" if source == revision else "historical-only",
        "manifest": manifest_path,
        "verification": verification_path,
        "tests": len(verification["tests"]),
        "rule": (
            "Observed baseline only; compare source and test identity before "
            "using results. Historical evidence is not current qualification."
        ),
    }, verification


def write_baseline(
    output: Path,
    paths: set[str],
    read: Callable[[str], str],
    source: str,
) -> dict[str, Any]:
    """Project formal cases into direct ID records and compact discovery indexes."""
    index, verification = published_baseline(paths, read, source)
    runtime = _observed_runtime(index, verification, paths, read)
    if runtime is not None:
        index["native_runtime"] = runtime
    directory = output / "evidence"
    directory.mkdir()
    groups: dict[str, dict[str, Any]] = defaultdict(dict)
    seen = set()
    for test in verification.get("tests", []):
        identifier = test["id"]
        if not re.fullmatch(r"TEST-[A-Z0-9]+(?:-[A-Z0-9]+)*", identifier):
            raise ValueError(f"Invalid published test identity: {identifier}")
        if identifier in seen:
            raise ValueError(f"Duplicate published test identity: {identifier}")
        seen.add(identifier)
        prefix = identifier.split("-")[1].lower()
        relative = f"evidence/tests/{identifier.lower()}.json"
        cases = [_case(case, index["step"], paths) for case in test["cases"]]
        record = {key: value for key, value in test.items() if key != "cases"}
        _write(
            output / relative,
            {
                "schema": 1,
                "kind": index["kind"],
                "source_sha": index["source_sha"],
                "step": index["step"],
                "path_base": index["path_base"],
                **(
                    {"native_runtime": runtime}
                    if runtime is not None
                    and any(c.get("native") is True for c in cases)
                    else {}
                ),
                "test": {**record, "cases": cases},
            },
        )
        groups[prefix][identifier] = {"record": relative, "cases": len(cases)}
    index["logical_prefixes"] = {}
    index["test_record"] = "evidence/tests/<TEST-ID lowercase>.json"
    for prefix, tests in sorted(groups.items()):
        relative = f"evidence/ids/{prefix}.json"
        _write(
            output / relative,
            {
                "schema": 1,
                "kind": index["kind"],
                "source_sha": index["source_sha"],
                "step": index["step"],
                "path_base": index["path_base"],
                "tests": tests,
            },
        )
        index["logical_prefixes"][prefix] = relative
    _write(directory / "index.json", index)
    return index


def _observed_runtime(
    index: dict[str, Any],
    verification: dict[str, Any],
    paths: set[str],
    read: Callable[[str], str],
) -> str | None:
    """Link the retained primary runtime only when the observed inventory agrees."""
    if index["status"] != "available":
        return None
    observed = verification.get("runtime")
    if not isinstance(observed, dict) or not observed:
        return None
    target = _retained(index["step"], "runtime.json", paths)
    if target is None:
        return None
    try:
        retained = json.loads(read(target))
    except (ValueError, KeyError):
        return None
    return target if retained == observed else None


def _case(case: dict[str, Any], step: str, paths: set[str]) -> dict[str, Any]:
    record = {
        key: value for key, value in case.items() if key not in {"report", "artifacts"}
    }
    if report := _retained(step, case.get("report", ""), paths):
        record["report"] = report
    record["artifacts"] = [
        {**artifact, "path": target}
        for artifact in case.get("artifacts", [])
        if (target := _retained(step, artifact["path"], paths))
    ]
    return record


def _retained(step: str, relative: str, paths: set[str]) -> str | None:
    path = PurePosixPath(relative)
    target = f"{step}/{path}"
    if path.is_absolute() or ".." in path.parts or target not in paths:
        return None
    return target


def _write(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


def _git(root: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


if __name__ == "__main__":
    main()
