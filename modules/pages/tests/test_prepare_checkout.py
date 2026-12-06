"""Prove the Pages input fetch against an actual shallow Git checkout."""

import json
import subprocess
from pathlib import Path

import pytest

from forge_dev_tools.pages.git_source import GitSource
from forge_dev_tools.pages.prepare_checkout import archive_index_path, prepare_checkout
from forge_dev_tools.pages.publish import publish


@pytest.mark.parametrize(
    "index_path",
    [
        "docs/history/snapshots.json",
        "docs/dhf/history/snapshots.json",
        "modules/archive/data/legacy-snapshots.json",
    ],
)
def test_exact_refs_and_historical_sources(tmp_path: Path, index_path: str) -> None:
    repo, checkout, qualified, snapshot, unrelated = _repositories(tmp_path, index_path)
    head = _git(checkout, "rev-parse", "HEAD")
    prepare_checkout(checkout)
    reader = GitSource(checkout)
    assert _git(checkout, "rev-parse", "HEAD") == head
    assert _git(checkout, "rev-parse", "--is-shallow-repository") == "true"
    assert reader.revision("refs/remotes/origin/main") == _git(
        repo, "rev-parse", "main"
    )
    assert reader.revision("refs/remotes/origin/dev") == _git(repo, "rev-parse", "dev")
    assert reader.revision("refs/remotes/origin/build/main") is not None
    assert reader.revision("refs/remotes/origin/gh-pages") is not None
    assert reader.revision("refs/remotes/origin/build/test") is None
    assert reader.revision("refs/tags/snapshot/step0001") == snapshot
    assert reader.revision(qualified) == qualified
    assert reader.read(qualified, "step.txt") == "step0001"
    assert reader.revision("refs/remotes/origin/unrelated") is None
    assert reader.revision("refs/tags/unrelated") is None
    assert reader.revision(unrelated) is None


def test_archive_index_path_rejects_mixed_indices() -> None:
    assert archive_index_path(set()) is None
    with pytest.raises(ValueError, match="Mixed historical archive indices"):
        archive_index_path(
            {
                "docs/dhf/history/snapshots.json",
                "modules/archive/data/legacy-snapshots.json",
            }
        )


def test_missing_required_source_does_not_render_from_current(tmp_path: Path) -> None:
    repo, checkout, _, _, _ = _repositories(tmp_path)
    _git(repo, "checkout", "-q", "build/main")
    _commit(
        repo,
        "step0001/manifest.json",
        json.dumps({"source_sha": "f" * 40}),
    )
    _git(repo, "push", "-q", "origin", "build/main")
    head = _git(checkout, "rev-parse", "HEAD")
    with pytest.raises(subprocess.CalledProcessError):
        prepare_checkout(checkout)
    assert _git(checkout, "rev-parse", "HEAD") == head


def test_optional_published_candidate_resolves_only_exact_commit(
    tmp_path: Path,
) -> None:
    repo, checkout, _, _, candidate = _repositories(tmp_path)
    _git(repo, "checkout", "-qb", "build/test", "main")
    _commit(
        repo, "owner.json", json.dumps({"status": "published", "merge_sha": candidate})
    )
    _git(repo, "push", "-q", "origin", "build/test")
    prepare_checkout(checkout)
    reader = GitSource(checkout)
    assert reader.revision("refs/remotes/origin/build/test") is not None
    assert reader.revision(candidate) == candidate
    assert reader.revision("refs/remotes/origin/unrelated") is None


def test_publish_from_shallow_checkout_preserves_history(tmp_path: Path) -> None:
    _, checkout, _, _, _ = _repositories(tmp_path)
    remote = tmp_path / "remote.git"
    previous = _git(remote, "rev-parse", "gh-pages")
    prepare_checkout(checkout)
    site = tmp_path / "rendered"
    for page in ("index.html", "dev/index.html", "pr/index.html"):
        target = site / page
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page, encoding="utf-8")
    publish(checkout, site)
    assert _git(remote, "rev-parse", "gh-pages^") == previous
    assert _git(remote, "show", "gh-pages:dev/index.html") == "dev/index.html"
    published = _git(remote, "rev-parse", "gh-pages")
    (site / "dev/index.html").write_text("updated", encoding="utf-8")
    publish(checkout, site)
    assert _git(remote, "rev-parse", "gh-pages^") == published
    assert _git(remote, "show", "gh-pages:dev/index.html") == "updated"


def _repositories(
    tmp_path: Path, index_path: str = "docs/dhf/history/snapshots.json"
) -> tuple[Path, Path, str, str, str]:
    repo = tmp_path / "source"
    repo.mkdir()
    _git(repo, "init", "-q", "-b", "main")
    _git(repo, "config", "user.name", "Test")
    _git(repo, "config", "user.email", "test@example.invalid")
    snapshot = _commit(repo, "step.txt", "step0001")
    _git(repo, "tag", "snapshot/step0001", snapshot)
    qualified = _commit(repo, "qualified.txt", "exact old source")
    _commit(repo, "step.txt", "step0002")
    _commit(
        repo,
        index_path,
        json.dumps({"steps": {"step0001": {"commit": snapshot}}}),
    )
    _git(repo, "branch", "dev")
    _git(repo, "checkout", "-qb", "build/main")
    _commit(repo, "step0001/manifest.json", json.dumps({"source_sha": qualified}))
    _git(repo, "checkout", "-qb", "gh-pages", "main")
    _commit(repo, "index.html", "page")
    _git(repo, "checkout", "-qb", "unrelated", "main")
    unrelated = _commit(repo, "unrelated.txt", "not a Pages input")
    _git(repo, "tag", "unrelated")
    _git(repo, "checkout", "-q", "main")
    remote = tmp_path / "remote.git"
    _git(tmp_path, "clone", "-q", "--bare", str(repo), str(remote))
    _git(remote, "config", "uploadpack.allowReachableSHA1InWant", "true")
    _git(repo, "remote", "add", "origin", remote.as_uri())
    checkout = tmp_path / "checkout"
    _git(
        tmp_path,
        "clone",
        "-q",
        "--depth=1",
        "--no-tags",
        "--branch",
        "dev",
        remote.as_uri(),
        str(checkout),
    )
    return repo, checkout, qualified, snapshot, unrelated


def _commit(repo: Path, path: str, text: str) -> str:
    target = repo / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(text, encoding="utf-8")
    _git(repo, "add", path)
    _git(repo, "commit", "-qm", path)
    return _git(repo, "rev-parse", "HEAD")


def _git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()
