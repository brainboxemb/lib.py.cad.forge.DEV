"""Prove archive immutability and publication with a real local Git remote."""

import json
import subprocess
from pathlib import Path

import pytest

from forge_dev_tools import archive
from forge_dev_tools.archive import archive_accepted, maintenance_entries, verify_legacy


@pytest.mark.parametrize("targeted_checkout", [False, True])
@pytest.mark.parametrize("parked", [False, True])
def test_archive_exact_source_and_evidence(
    tmp_path: Path,
    targeted_checkout: bool,
    parked: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _check_archive(
        tmp_path, targeted_checkout, parked, "docs/history/snapshots.json", monkeypatch
    )


@pytest.mark.parametrize("targeted_checkout", [False, True])
@pytest.mark.parametrize("parked", [False, True])
def test_archive_dhf_exact_source_and_evidence(
    tmp_path: Path,
    targeted_checkout: bool,
    parked: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _check_archive(
        tmp_path,
        targeted_checkout,
        parked,
        "docs/dhf/history/snapshots.json",
        monkeypatch,
    )


@pytest.mark.parametrize("targeted_checkout", [False, True])
@pytest.mark.parametrize("parked", [False, True])
def test_archive_module_index_exact_source_and_evidence(
    tmp_path: Path,
    targeted_checkout: bool,
    parked: bool,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _check_archive(
        tmp_path,
        targeted_checkout,
        parked,
        "modules/archive/data/legacy-snapshots.json",
        monkeypatch,
    )


def test_archive_index_rejects_missing_or_multiple_paths(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="exactly one legacy snapshot index"):
        verify_legacy(tmp_path)
    for path in (
        "docs/dhf/history/snapshots.json",
        "modules/archive/data/legacy-snapshots.json",
    ):
        target = tmp_path / path
        target.parent.mkdir(parents=True)
        target.write_text("{}")
    with pytest.raises(ValueError, match="exactly one legacy snapshot index"):
        verify_legacy(tmp_path)


def _check_archive(
    tmp_path: Path,
    targeted_checkout: bool,
    parked: bool,
    index_path: str,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    step_name = "step0003" if parked else "step0002"
    repo = tmp_path / "source"
    remote = tmp_path / "remote.git"
    repo.mkdir()
    subprocess.run(["git", "init", "--bare", str(remote)], check=True)

    def git(*args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(repo), *args], text=True
        ).strip()

    git("init", "-b", "dev")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.invalid")
    for step in ("step0000", "step0001"):
        (repo / step).mkdir()
        (repo / step / "README.md").write_text(step)
    git("add", ".")
    git("commit", "-m", "legacy")
    baseline = git("rev-parse", "HEAD")
    rows = {}
    parent = baseline
    for step in ("step0000", "step0001"):
        tree = git("rev-parse", f"{baseline}:{step}")
        parent = git("commit-tree", tree, "-p", parent, "-m", f"Archive {step}")
        rows[step] = {
            "commit": parent,
            "tree": tree,
            "legacy_source": baseline,
            "legacy_path": step,
        }
    git("branch", "archive/steps", parent)
    git("rm", "-r", "step0000", "step0001")
    (repo / "step.txt").write_text(f"{step_name}\n")
    index = repo / index_path
    index.parent.mkdir(parents=True)
    index.write_text(
        json.dumps(
            {
                "schema": 1,
                "archive": "archive/steps",
                "legacy_source": baseline,
                "steps": rows,
            }
        )
    )
    git("add", ".")
    git("commit", "-m", "active source")
    source = git("rev-parse", "HEAD")
    git("switch", "--orphan", "build/dev")
    (repo / step_name).mkdir()
    manifest = repo / step_name / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "source_sha": source,
                "branch": "dev",
                "step": step_name,
                "exploratory": False,
                "result": "passed",
                "native_scope": "primary",
                "gates": dict.fromkeys(
                    ("static", "unit", "integration", "docs", "backend"), "passed"
                ),
            }
        )
    )
    git("add", ".")
    git("commit", "-m", "published qualification")
    evidence = git("rev-parse", "HEAD")
    git("switch", "dev")
    git("remote", "add", "origin", str(remote))
    git("push", "origin", "dev", "archive/steps", "build/dev")

    if targeted_checkout:
        subprocess.run(
            ["git", "-C", str(remote), "config", "uploadpack.allowFilter", "true"],
            check=True,
        )
        subprocess.run(
            [
                "git",
                "-C",
                str(remote),
                "config",
                "uploadpack.allowAnySHA1InWant",
                "true",
            ],
            check=True,
        )
        repo = tmp_path / "targeted"
        subprocess.run(
            [
                "git",
                "clone",
                "--branch",
                "dev",
                "--single-branch",
                "--depth=1",
                "--no-tags",
                "--filter=blob:none",
                remote.as_uri(),
                str(repo),
            ],
            check=True,
        )
        assert git("rev-parse", "--is-shallow-repository") == "true"
        git(
            "fetch",
            "--unshallow",
            "--no-tags",
            "--filter=blob:none",
            "origin",
            "+refs/heads/dev:refs/remotes/origin/dev",
            "+refs/heads/build/dev:refs/remotes/origin/build/dev",
            "+refs/heads/archive/steps:refs/remotes/origin/archive/steps",
        )
        assert git("rev-parse", "--is-shallow-repository") == "false"
        assert not git("tag", "--list")
        git("config", "user.name", "Test")
        git("config", "user.email", "test@example.invalid")

    assert verify_legacy(repo) == rows
    with pytest.raises(ValueError, match="checkout differs"):
        archive_accepted(repo, baseline, evidence)
    with monkeypatch.context() as patch:
        patch.setattr(archive, "PARKED_STEPS", frozenset({step_name}))
        with pytest.raises(ValueError, match="Cannot archive parked milestone"):
            archive_accepted(repo, source, evidence)
    if parked:
        with pytest.raises(ValueError, match="accepted step order"):
            archive_accepted(repo, source, evidence)
        monkeypatch.setattr(archive, "PARKED_STEPS", frozenset({"step0002"}))
        git("push", "origin", f"{parent}:refs/tags/snapshot/step0002")
        with pytest.raises(ValueError, match="must not have snapshot tags"):
            archive_accepted(repo, source, evidence)
        git("push", "origin", ":refs/tags/snapshot/step0002")
    commit = archive_accepted(repo, source, evidence)
    assert git("rev-parse", f"{commit}^{{tree}}") == git(
        "rev-parse", f"{source}^{{tree}}"
    )
    assert git("rev-parse", f"{commit}^1") == parent
    assert git("rev-parse", f"{commit}^2") == source
    assert archive_accepted(repo, source, evidence) == commit
    tags = git("ls-remote", "--tags", "origin").splitlines()
    assert {line.split()[1] for line in tags} == {
        "refs/tags/snapshot/step0000",
        "refs/tags/snapshot/step0001",
        f"refs/tags/snapshot/{step_name}",
    }
    assert [row["step"] for row in maintenance_entries(repo, "all")] == [
        "step0000",
        "step0001",
        step_name,
    ]
    assert [row["step"] for row in maintenance_entries(repo, "all", qualify=True)] == [
        "step0001",
        step_name,
    ]
    if parked:
        with pytest.raises(ValueError, match="Unknown archived step"):
            maintenance_entries(repo, "step0002")
        with monkeypatch.context() as patch:
            patch.setattr(archive, "PARKED_STEPS", frozenset())
            with pytest.raises(ValueError, match="Invalid archived milestone"):
                maintenance_entries(repo, "all")
    assert maintenance_entries(repo, step_name) == [
        {"step": step_name, "archive": commit, "source": source}
    ]
    assert maintenance_entries(repo, "step0001") == [
        {"step": "step0001", "archive": rows["step0001"]["commit"], "source": baseline}
    ]
    with pytest.raises(ValueError, match="not executable"):
        maintenance_entries(repo, "step0000", qualify=True)

    git("push", "origin", ":refs/tags/snapshot/step0001")
    with pytest.raises(ValueError, match="Missing or different immutable tag"):
        maintenance_entries(repo, "all")
    git("push", "origin", f"{rows['step0001']['commit']}:refs/tags/snapshot/step0001")
    git("push", "origin", f":refs/tags/snapshot/{step_name}")
    with pytest.raises(ValueError, match="Archive tip differs"):
        maintenance_entries(repo, "all")
