"""Publish only the generated agent documentation subtree on build/dev."""

import json
import os
import re
import subprocess
import tempfile
from pathlib import Path

from forge_dev_tools.agent_bundle import build_bundle
from forge_dev_tools.published_evidence import write_baseline

_SOURCE_REF = "refs/heads/dev"
_TARGET_REF = "refs/heads/build/dev"


def main() -> None:
    """Publish a clean, exact dev source revision from trusted CI."""
    if os.environ["GITHUB_REF_NAME"] != "dev":
        raise ValueError("Agent publication is restricted to dev")
    print(publish_agent(Path.cwd(), os.environ["GITHUB_SHA"]))


def publish_agent(repo: Path, source: str) -> str:
    """Append agent docs without touching any accepted evidence paths."""
    repo = repo.resolve()
    if not re.fullmatch(r"[a-f0-9]{40}", source):
        raise ValueError("Invalid source revision")
    expected = _refs(repo)
    _require_source(repo, source, expected)
    parent = expected.get(_TARGET_REF)
    if not parent:
        raise ValueError("Expected existing build/dev evidence branch")
    _git(repo, "fetch", "--depth=1", "--no-tags", "origin", _TARGET_REF)
    if _git(repo, "rev-parse", "FETCH_HEAD") != parent:
        raise RuntimeError("Publication target moved during fetch")
    with tempfile.TemporaryDirectory(prefix="forge-agent-") as directory:
        work = Path(directory)
        manifest = build_bundle(repo, work / "agent")
        if manifest["source_sha"] != source or manifest["kind"] != "source-only":
            raise ValueError("Invalid generated source identity")
        _add_baseline(repo, work / "agent", parent, source)
        commit = _prepare_commit(repo, work, parent, source)
    actual = _refs(repo)
    _require_source(repo, source, actual)
    if actual != expected:
        raise RuntimeError("Publication source or target moved")
    if commit != parent:
        _git(
            repo,
            "push",
            f"--force-with-lease={_TARGET_REF}:{parent}",
            "origin",
            f"{commit}:{_TARGET_REF}",
        )
    return commit


def _add_baseline(repo: Path, output: Path, parent: str, source: str) -> None:
    paths = set(_git(repo, "ls-tree", "-r", "--name-only", parent).splitlines())
    baseline = write_baseline(
        output, paths, lambda path: _git(repo, "show", f"{parent}:{path}"), source
    )
    target = output / "index.json"
    index = json.loads(target.read_text())
    index["qualification"]["published_baseline"] = "evidence/index.json"
    if baseline["status"] == "available":
        index["qualification"]["published_test_record"] = baseline["test_record"]
    target.write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )
    with (output / "index.md").open("a", encoding="utf-8") as stream:
        stream.write(
            "\n[Published baseline evidence](evidence/index.json) — "
            "compare source identities before interpreting results.\n"
        )
        if baseline["status"] == "available":
            stream.write(
                "\nKnown observed TEST-ID: `evidence/tests/<TEST-ID lowercase>.json`. "
                "Native results may link the retained primary runtime; compare "
                "source identities before treating any result as current.\n"
            )


def _prepare_commit(repo: Path, work: Path, parent: str, source: str) -> str:
    env = {
        **os.environ,
        "GIT_INDEX_FILE": str(work / "index"),
        "GIT_AUTHOR_NAME": "github-actions[bot]",
        "GIT_AUTHOR_EMAIL": "41898282+github-actions[bot]@users.noreply.github.com",
        "GIT_COMMITTER_NAME": "github-actions[bot]",
        "GIT_COMMITTER_EMAIL": (
            "41898282+github-actions[bot]@users.noreply.github.com"
        ),
    }
    git_dir = _git(repo, "rev-parse", "--absolute-git-dir")
    _git(repo, "read-tree", parent, env=env)
    _git(
        work,
        f"--git-dir={git_dir}",
        f"--work-tree={work}",
        "add",
        "-f",
        "-A",
        "--",
        "agent",
        env=env,
    )
    tree = _git(repo, "write-tree", env=env)
    if tree == _git(repo, "rev-parse", f"{parent}^{{tree}}"):
        return parent
    changed = _git(repo, "diff-tree", "-r", "--name-only", parent, tree)
    if not changed or any(
        not path.startswith("agent/") for path in changed.splitlines()
    ):
        raise RuntimeError("Agent publication would modify non-agent paths")
    return _git(
        repo,
        "commit-tree",
        tree,
        "-p",
        parent,
        "-m",
        f"build: agent documentation at {source}",
        env=env,
    )


def _require_source(repo: Path, source: str, refs: dict[str, str]) -> None:
    if refs.get(_SOURCE_REF) != source or _git(repo, "rev-parse", "HEAD") != source:
        raise RuntimeError("Publication source moved")
    if _git(repo, "status", "--porcelain", "--untracked-files=normal"):
        raise ValueError("Agent publication requires a clean source checkout")


def _refs(repo: Path) -> dict[str, str]:
    lines = _git(repo, "ls-remote", "--heads", "origin", _SOURCE_REF, _TARGET_REF)
    return {ref: sha for sha, ref in (line.split() for line in lines.splitlines())}


def _git(repo: Path, *args: str, env: dict[str, str] | None = None) -> str:
    return subprocess.check_output(["git", *args], cwd=repo, env=env, text=True).strip()


if __name__ == "__main__":
    main()
