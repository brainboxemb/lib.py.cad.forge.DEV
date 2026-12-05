"""Exercise agent-only publication against real Git refs and evidence trees."""

import json
import subprocess
from pathlib import Path

import pytest

from forge_dev_tools import publish_agent


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    origin = tmp_path / "origin.git"
    seed = tmp_path / "seed"
    repo = tmp_path / "source"
    _git(tmp_path, "init", "--bare", str(origin))
    _git(tmp_path, "init", "-b", "dev", str(seed))
    _git(seed, "config", "user.name", "Test")
    _git(seed, "config", "user.email", "test@example.invalid")
    (seed / "source.txt").write_text("source")
    _git(seed, "add", ".")
    _git(seed, "commit", "-m", "source")
    _git(seed, "remote", "add", "origin", origin.as_uri())
    _git(seed, "push", "origin", "dev")
    source = _git(seed, "rev-parse", "HEAD")
    _git(seed, "switch", "--orphan", "build/dev")
    (seed / "step0100").mkdir()
    baseline = "a" * 40
    (seed / "step0100" / "manifest.json").write_text(
        json.dumps(
            {
                "step": "step0100",
                "source_sha": baseline,
                "branch": "dev",
                "result": "passed",
                "exploratory": False,
                "native_scope": "primary",
                "gates": dict.fromkeys(
                    ("static", "unit", "integration", "docs", "backend"), "passed"
                ),
            }
        )
    )
    (seed / "step0100/tests").mkdir()
    (seed / "step0100/tests/verification.json").write_text(
        json.dumps(
            {
                "schema": 1,
                "step": "step0100",
                "source_sha": baseline,
                "source_clean": True,
                "exploratory": False,
                "native_scope": "primary",
                "tests": [],
            }
        )
    )
    (seed / "agent").mkdir()
    (seed / "agent" / "obsolete.md").write_text("obsolete")
    _git(seed, "add", ".")
    _git(seed, "commit", "-m", "retained evidence")
    _git(seed, "push", "origin", "build/dev")
    parent = _git(seed, "rev-parse", "HEAD")
    _git(tmp_path, "clone", "--depth=1", "-b", "dev", origin.as_uri(), str(repo))

    def bundle(root, output):
        assert root == repo
        output.mkdir()
        (output / "index.md").write_text("generated context\n")
        (output / "index.json").write_text(json.dumps({"qualification": {}}))
        return {"source_sha": source, "kind": "source-only"}

    monkeypatch.setattr(publish_agent, "build_bundle", bundle)
    return origin, seed, repo, source, parent


def test_replaces_only_agent_subtree(checkout):
    origin, _, repo, source, parent = checkout
    index = (repo / ".git/index").read_bytes()
    commit = publish_agent.publish_agent(repo, source)
    assert _git(origin, "rev-parse", "build/dev") == commit
    assert _git(origin, "rev-parse", f"{commit}^") == parent
    assert _git(origin, "rev-parse", f"{commit}:step0100") == _git(
        origin, "rev-parse", f"{parent}:step0100"
    )
    assert set(
        _git(origin, "ls-tree", "-r", "--name-only", commit, "agent").splitlines()
    ) == {"agent/index.md", "agent/index.json", "agent/evidence/index.json"}
    baseline = json.loads(_git(origin, "show", f"{commit}:agent/evidence/index.json"))
    assert baseline["status"] == "available"
    assert baseline["relationship"] == "historical-only"
    assert baseline["source_sha"] == "a" * 40
    assert baseline["context_source_sha"] == source
    root = json.loads(_git(origin, "show", f"{commit}:agent/index.json"))
    assert root["qualification"]["published_test_record"] == baseline["test_record"]
    assert "Published baseline evidence" in _git(
        origin, "show", f"{commit}:agent/index.md"
    )
    assert _git(repo, "rev-parse", "HEAD") == source
    assert (repo / ".git/index").read_bytes() == index
    assert publish_agent.publish_agent(repo, source) == commit


def test_rejects_moved_source(checkout):
    origin, seed, repo, source, parent = checkout
    _git(seed, "switch", "dev")
    (seed / "source.txt").write_text("new")
    _git(seed, "commit", "-am", "move")
    _git(seed, "push", "origin", "dev")
    with pytest.raises(RuntimeError, match="source moved"):
        publish_agent.publish_agent(repo, source)
    assert _git(origin, "rev-parse", "build/dev") == parent


def test_rejects_dirty_source(checkout):
    origin, _, repo, source, parent = checkout
    (repo / "source.txt").write_text("dirty")
    with pytest.raises(ValueError, match="clean source"):
        publish_agent.publish_agent(repo, source)
    assert _git(origin, "rev-parse", "build/dev") == parent


def test_rejects_target_race(checkout, monkeypatch):
    origin, _, repo, source, parent = checkout
    original = publish_agent._git

    def race(repo, *args, **kwargs):
        if args[0] == "push":
            _git(origin, "update-ref", "refs/heads/build/dev", source, parent)
        return original(repo, *args, **kwargs)

    monkeypatch.setattr(publish_agent, "_git", race)
    with pytest.raises(subprocess.CalledProcessError):
        publish_agent.publish_agent(repo, source)
    assert _git(origin, "rev-parse", "build/dev") == source


def _git(repo: Path, *args: str) -> str:
    return subprocess.check_output(["git", *args], cwd=repo, text=True).strip()


def test_unavailable_baseline_has_no_direct_locator(checkout):
    origin, seed, repo, source, _ = checkout
    (seed / "step0100/tests/verification.json").unlink()
    _git(seed, "add", "-A")
    _git(seed, "commit", "-m", "incomplete baseline")
    _git(seed, "push", "origin", "build/dev")
    commit = publish_agent.publish_agent(repo, source)
    root = json.loads(_git(origin, "show", f"{commit}:agent/index.json"))
    baseline = json.loads(_git(origin, "show", f"{commit}:agent/evidence/index.json"))
    assert baseline["status"] == "unavailable"
    assert "published_test_record" not in root["qualification"]
    assert root["qualification"]["published_baseline"] == "evidence/index.json"
