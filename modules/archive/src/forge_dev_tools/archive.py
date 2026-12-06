"""Verify immutable historical trees and archive accepted development revisions."""

import argparse
import json
import re
import subprocess
from pathlib import Path
from typing import Any

ARCHIVE = "refs/heads/archive/steps"
TAG_PREFIX = "refs/tags/snapshot/"
INDEX = "modules/archive/data/legacy-snapshots.json"
LEGACY_INDICES = ("docs/history/snapshots.json", "docs/dhf/history/snapshots.json")
STEP = re.compile(r"step[0-9]{4}")
SHA = re.compile(r"[0-9a-f]{40}")
# Maintainer-approved non-accepted milestone: #403 / Change 0141.
PARKED_STEPS = frozenset({"step0091"})


def verify_legacy(repo: Path) -> dict[str, dict[str, str]]:
    """Prove the complete ordered migration against the original Git trees."""
    paths = [
        repo / path for path in (INDEX, *LEGACY_INDICES) if (repo / path).is_file()
    ]
    if len(paths) != 1:
        raise ValueError("Expected exactly one legacy snapshot index")
    data = json.loads(paths[0].read_text(encoding="utf-8"))
    baseline = data["legacy_source"]
    steps = data["steps"]
    if data["schema"] != 1 or data["archive"] != "archive/steps":
        raise ValueError("Invalid archive index")
    _require_sha(baseline)
    names = [
        name
        for name in _git(repo, "ls-tree", "--name-only", baseline).splitlines()
        if STEP.fullmatch(name)
    ]
    if sorted(steps) != sorted(names):
        raise ValueError("Archive index differs from original inventory")
    parent = baseline
    for name in sorted(steps):
        row = steps[name]
        commit, tree = row["commit"], row["tree"]
        _require_sha(commit)
        _require_sha(tree)
        if (
            row["legacy_source"] != baseline
            or row["legacy_path"] != name
            or _git(repo, "rev-parse", f"{baseline}:{name}") != tree
            or _git(repo, "rev-parse", f"{commit}^{{tree}}") != tree
            or _git(repo, "rev-parse", f"{commit}^1") != parent
            or _git(repo, "show", "-s", "--format=%s", commit) != f"Archive {name}"
        ):
            raise ValueError(f"Historical snapshot mismatch: {name}")
        parent = commit
    return steps


def archive_accepted(repo: Path, source: str, evidence: str) -> str:
    """Append one accepted milestone and immutable aliases, without force pushes."""
    _require_sha(source)
    _require_sha(evidence)
    if _git(repo, "rev-parse", "HEAD") != source:
        raise ValueError("Archive checkout differs from accepted source")
    name = (repo / "step.txt").read_text(encoding="utf-8").strip()
    if not STEP.fullmatch(name):
        raise ValueError("Invalid active milestone")
    if name in PARKED_STEPS:
        raise ValueError(f"Cannot archive parked milestone: {name}")
    manifest = json.loads(_git(repo, "show", f"{evidence}:{name}/manifest.json"))
    if (
        manifest["source_sha"] != source
        or manifest["branch"] != "dev"
        or manifest["step"] != name
        or manifest["exploratory"]
        or manifest["result"] != "passed"
        or manifest["native_scope"] != "primary"
        or set(manifest["gates"])
        != {
            "static",
            "unit",
            "integration",
            "docs",
            "backend",
        }
        or set(manifest["gates"].values()) != {"passed"}
    ):
        raise ValueError("Only fully qualified development evidence can be archived")
    _git(
        repo,
        "fetch",
        "--no-tags",
        "origin",
        ARCHIVE,
        "refs/heads/dev",
        "refs/heads/build/dev",
    )
    refs = _remote_refs(repo)
    if any(f"{TAG_PREFIX}{step}" in refs for step in PARKED_STEPS):
        raise ValueError("Parked milestones must not have snapshot tags")
    _git(repo, "merge-base", "--is-ancestor", source, refs["refs/heads/dev"])
    _git(repo, "merge-base", "--is-ancestor", evidence, refs["refs/heads/build/dev"])
    parent = refs[ARCHIVE]
    legacy = verify_legacy(repo)
    _git(repo, "merge-base", "--is-ancestor", legacy[max(legacy)]["commit"], parent)
    pushes: list[str] = []
    for step, row in sorted(legacy.items()):
        _add_tag(pushes, refs, step, row["commit"])
    tree = _git(repo, "rev-parse", f"{source}^{{tree}}")
    tag = refs.get(f"{TAG_PREFIX}{name}")
    if tag:
        if _git(repo, "rev-parse", f"{tag}^{{tree}}") != tree:
            raise ValueError("An archived milestone cannot be changed")
        _git(repo, "merge-base", "--is-ancestor", tag, parent)
        commit = tag
    else:
        previous = _git(repo, "show", "-s", "--format=%s", parent)
        match = re.fullmatch(r"Archive (step[0-9]{4})", previous)
        if match is None or name != _next_accepted_step(match[1]):
            raise ValueError("Archive must advance in accepted step order")
        commit = _git(
            repo,
            "commit-tree",
            tree,
            "-p",
            parent,
            "-p",
            source,
            "-m",
            f"Archive {name}\n\nAccepted source {source}\nEvidence {evidence}",
        )
        pushes.append(f"{commit}:{ARCHIVE}")
        _add_tag(pushes, refs, name, commit)
    if pushes:
        _git(repo, "push", "--atomic", "origin", *pushes)
    return commit


def maintenance_entries(
    repo: Path, selection: str, *, qualify: bool = False
) -> list[dict[str, str]]:
    """Resolve explicitly selected historical sources, never a moving checkout."""
    legacy = verify_legacy(repo)
    rows = {
        name: {"step": name, "archive": row["commit"], "source": row["legacy_source"]}
        for name, row in legacy.items()
    }
    refs = _remote_refs(repo)
    tip = refs[ARCHIVE]
    _git(repo, "merge-base", "--is-ancestor", legacy[max(legacy)]["commit"], tip)
    for name, row in legacy.items():
        if refs.get(f"{TAG_PREFIX}{name}") != row["commit"]:
            raise ValueError(f"Missing or different immutable tag: {name}")
    parent = legacy[max(legacy)]["commit"]
    for ref, commit in sorted(refs.items()):
        name = ref.removeprefix(TAG_PREFIX)
        if not ref.startswith(TAG_PREFIX) or not STEP.fullmatch(name) or name in legacy:
            continue
        expected = _next_accepted_step(max(rows))
        source = _git(repo, "rev-parse", f"{commit}^2")
        if (
            name != expected
            or _git(repo, "rev-parse", f"{commit}^1") != parent
            or _git(repo, "show", f"{commit}:step.txt") != name
            or _git(repo, "show", "-s", "--format=%s", commit) != f"Archive {name}"
            or _git(repo, "rev-parse", f"{source}^{{tree}}")
            != _git(repo, "rev-parse", f"{commit}^{{tree}}")
        ):
            raise ValueError(f"Invalid archived milestone: {name}")
        rows[name] = {"step": name, "archive": commit, "source": source}
        parent = commit
    if parent != tip:
        raise ValueError("Archive tip differs from complete tagged history")
    names = sorted(rows) if selection == "all" else [selection]
    if qualify:
        if selection == "step0000":
            raise ValueError("Step0000 is tooling documentation, not executable CAD")
        names = [name for name in names if name != "step0000"]
    if not names or any(name not in rows for name in names):
        raise ValueError(f"Unknown archived step: {selection}")
    return [rows[name] for name in names]


def main() -> None:
    """Run an explicit archive or maintenance operation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("archive", "verify", "select"))
    parser.add_argument("--source")
    parser.add_argument("--evidence")
    parser.add_argument("--step", default="all")
    args = parser.parse_args()
    root = Path.cwd()
    if args.operation == "archive":
        if not args.source or not args.evidence:
            parser.error("Archive requires exact source and evidence SHAs")
        print(archive_accepted(root, args.source, args.evidence))
    else:
        rows = maintenance_entries(root, args.step, qualify=args.operation == "select")
        print(json.dumps({"include": rows}, separators=(",", ":")))


def _next_accepted_step(previous: str) -> str:
    """Advance across only explicitly recorded, non-accepted milestones."""
    number = int(previous[4:]) + 1
    while f"step{number:04d}" in PARKED_STEPS:
        number += 1
    return f"step{number:04d}"


def _require_sha(value: Any) -> None:
    if not isinstance(value, str) or not SHA.fullmatch(value):
        raise ValueError("Expected an immutable SHA")


def _remote_refs(repo: Path) -> dict[str, str]:
    lines = _git(repo, "ls-remote", "--refs", "origin")
    return {ref: sha for sha, ref in (line.split() for line in lines.splitlines())}


def _add_tag(pushes: list[str], refs: dict[str, str], step: str, commit: str) -> None:
    ref = f"{TAG_PREFIX}{step}"
    if ref in refs and refs[ref] != commit:
        raise ValueError(f"Immutable tag differs: {step}")
    if ref not in refs:
        pushes.append(f"{commit}:{ref}")


def _git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()


if __name__ == "__main__":
    main()
