"""Fetch only the immutable source and evidence needed by Pages."""

import argparse
import json
import re
import subprocess
import time
from pathlib import Path

from forge_dev_tools.pages.git_source import GitSource

_BRANCHES = ("main", "dev", "build/main", "build/dev", "build/test", "gh-pages")
_INDICES = (
    "modules/archive/data/legacy-snapshots.json",
    "docs/history/snapshots.json",
    "docs/dhf/history/snapshots.json",
)
_SHA = re.compile(r"[0-9a-f]{40}")
_MANIFEST = re.compile(r"step[0-9]{4}/manifest\.json")


def main() -> None:
    """Prepare a shallow renderer checkout without changing its HEAD."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path("."))
    args = parser.parse_args()
    prepare_checkout(args.repo.resolve())


def prepare_checkout(repo: Path, *, stable_only: bool = False) -> None:
    """Fetch exact tips, snapshot tags and missing qualified-source commits.

    Required historical sources must resolve. No fallback to current source.
    Both preview and publication use the same read-only input bootstrap.
    """
    started = time.monotonic()
    head = _git(repo, "rev-parse", "HEAD")
    refs = _advertised_refs(repo, stable_only=stable_only)
    destinations = {
        ref: ref.replace("refs/heads/", "refs/remotes/origin/", 1)
        if ref.startswith("refs/heads/")
        else ref
        for ref in refs
    }
    _fetch(repo, [f"+{ref}:{destinations[ref]}" for ref in sorted(refs)])
    for ref, sha in refs.items():
        if _git(repo, "rev-parse", destinations[ref]) != sha:
            raise RuntimeError(f"Pages input moved during fetch: {ref}")
    print(f"Pages exact refs: {len(refs)} in {time.monotonic() - started:.1f}s")

    reader = GitSource(repo)
    required = _required_sources(reader)
    missing = sorted(sha for sha in required if reader.revision(sha) is None)
    _fetch(repo, missing)
    unresolved = [sha for sha in missing if reader.revision(sha) != sha]
    if unresolved:
        raise RuntimeError(f"Required Pages source commits unavailable: {unresolved}")
    if not stable_only:
        _optional_candidate(reader, repo)
    if _git(repo, "rev-parse", "HEAD") != head:
        raise RuntimeError("Pages input fetch changed the renderer checkout")
    print(
        f"Pages exact sources: {len(required)} required, {len(missing)} fetched; "
        f"input fetch total {time.monotonic() - started:.1f}s"
    )


def archive_index_path(files: set[str]) -> str | None:
    """Resolve the single archive register in an exact Git source inventory."""
    paths = files.intersection(_INDICES)
    if len(paths) > 1:
        raise ValueError("Mixed historical archive indices")
    return next(iter(paths), None)


def _advertised_refs(repo: Path, *, stable_only: bool = False) -> dict[str, str]:
    branches = _BRANCHES[:4] if stable_only else _BRANCHES
    patterns = [f"refs/heads/{name}" for name in branches]
    output = _git(
        repo, "ls-remote", "--refs", "origin", *patterns, "refs/tags/snapshot/*"
    )
    refs = {}
    for line in output.splitlines():
        sha, ref = line.split()
        if not _SHA.fullmatch(sha):
            raise ValueError(f"Invalid advertised object ID: {sha}")
        if ref not in patterns and not re.fullmatch(
            r"refs/tags/snapshot/step[0-9]{4}", ref
        ):
            continue
        refs[ref] = sha
    for name in ("main", "dev"):
        if f"refs/heads/{name}" not in refs:
            raise RuntimeError(f"Missing Pages source branch: {name}")
    return refs


def _required_sources(reader: GitSource) -> set[str]:
    required: set[str] = set()
    for lane in ("main", "dev"):
        source = reader.revision(f"refs/remotes/origin/{lane}")
        if source is not None:
            files = set(reader.files(source))
            path = archive_index_path(files)
            if path is not None:
                data = json.loads(reader.read(source, path))
                for row in data["steps"].values():
                    required.add(_source_sha(row["commit"]))
        evidence = reader.revision(f"refs/remotes/origin/build/{lane}")
        if evidence is not None:
            for path in reader.files(evidence):
                if _MANIFEST.fullmatch(path):
                    data = json.loads(reader.read(evidence, path))
                    sha = data.get("source_sha")
                    if isinstance(sha, str) and _SHA.fullmatch(sha):
                        required.add(sha)
    return required


def _source_sha(value: str) -> str:
    if not isinstance(value, str) or not _SHA.fullmatch(value):
        raise ValueError(f"Invalid snapshot source commit: {value}")
    return value


def _optional_candidate(reader: GitSource, repo: Path) -> None:
    build = reader.revision("refs/remotes/origin/build/test")
    if build is None or "owner.json" not in reader.files(build):
        return
    owner = json.loads(reader.read(build, "owner.json"))
    if owner.get("status") != "published":
        return
    sha = _source_sha(owner["merge_sha"])
    if reader.revision(sha) is None:
        try:
            _fetch(repo, [sha])
        except subprocess.CalledProcessError:
            print(
                "Published PR source unavailable by exact SHA; existing stale policy applies"
            )


def _fetch(repo: Path, refspecs: list[str]) -> None:
    if refspecs:
        _git(
            repo, "fetch", "--depth=1", "--no-tags", "--no-filter", "origin", *refspecs
        )


def _git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()


if __name__ == "__main__":
    main()
