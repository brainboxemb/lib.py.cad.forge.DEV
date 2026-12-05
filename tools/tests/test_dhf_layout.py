"""Prove the controlled source relocation without changing contract semantics."""

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

from forge_dev_tools.modeling_api import load_contract, specification_api_ids
from forge_dev_tools.pages.generator import SiteGenerator
from forge_dev_tools.pages.git_source import GitSource
from forge_dev_tools.specifications import load_specifications

ROOT = Path(__file__).resolve().parents[2]


def test_dhf_is_the_single_current_authority(tmp_path: Path) -> None:
    docs = ROOT / "docs"
    assert {path.name for path in docs.iterdir()} == {"README.md", "dhf", "notes"}
    assert (ROOT / "api").is_dir()
    assert (docs / "dhf/changes").is_dir()
    assert not (docs / "dhf/api").exists()
    assert not (docs / "notes/specifications").exists()

    operations = load_contract(ROOT)
    ids = specification_api_ids(ROOT, operations)
    current = load_specifications(ROOT, ids)
    assert current is not None

    # Reconstruct the old layout from the same exact authored bytes.
    legacy = tmp_path / "legacy"
    old = legacy / "docs"
    old.mkdir(parents=True)
    (legacy / "step.txt").write_text((ROOT / "step.txt").read_text())
    for name in ("specifications", "verification"):
        shutil.copytree(docs / "dhf" / name, old / name)
    shutil.copyfile(docs / "dhf/requirements/README.md", old / "requirements.md")
    historic = load_specifications(legacy, ids)
    assert historic is not None
    expected = json.loads(json.dumps(current).replace("docs/dhf/", "docs/"))
    assert historic == expected

    # Never read a second, competing authority.
    (legacy / "docs/dhf").mkdir()
    with pytest.raises(ValueError, match="Mixed DHF and legacy"):
        load_specifications(legacy, ids)


def test_dhf_contract_changes_invalidate_retained_evidence(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-b", "main", str(tmp_path)], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.name", "Test"], check=True
    )
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.email", "test@example.invalid"],
        check=True,
    )
    reader = GitSource(tmp_path)
    generator = SiteGenerator(reader, "owner/repo")

    def commit(message: str) -> str:
        subprocess.run(["git", "add", "."], cwd=tmp_path, check=True)
        subprocess.run(["git", "commit", "-m", message], cwd=tmp_path, check=True)
        revision = reader.revision("HEAD")
        assert revision is not None
        return revision

    (tmp_path / "step.txt").write_text("step0094\n")
    requirement = tmp_path / "docs/dhf/requirements/README.md"
    requirement.parent.mkdir(parents=True)
    requirement.write_text("original requirement")
    spec = tmp_path / "docs/dhf/specifications/box.yml"
    spec.parent.mkdir()
    spec.write_text("original specification")
    verification = tmp_path / "docs/dhf/verification/box.yml"
    verification.parent.mkdir()
    verification.write_text("original verification")
    accepted = commit("accepted")
    note = tmp_path / "docs/notes/plan.md"
    note.parent.mkdir()
    note.write_text("working notes")
    planning = commit("notes only")
    assert generator._matches_step("step0094", accepted, planning, False)
    for path in (requirement, spec, verification):
        original = path.read_text()
        path.write_text("changed")
        changed = commit("changed formal source")
        assert not generator._matches_step("step0094", accepted, changed, False)
        path.write_text(original)
        restored = commit("restored formal source")
        assert generator._matches_step("step0094", accepted, restored, False)


def test_active_documentation_map_has_resolvable_relative_links() -> None:
    docs = ROOT / "docs"
    dhf = docs / "dhf"
    paths = [
        ROOT / "AGENTS.md",
        ROOT / "README.md",
        ROOT / "design-log.md",
        ROOT / "model-authoring.md",
        ROOT / "test-migration.md",
        docs / "README.md",
        dhf / "README.md",
        dhf / "changes/README.md",
        dhf / "history/README.md",
        dhf / "verification/authoring.md",
        docs / "notes/README.md",
        docs / "notes/plan.md",
        docs / "notes/handoff.md",
        *sorted((dhf / "architecture").glob("*.md")),
        *sorted((dhf / "requirements").glob("*.md")),
        *sorted((dhf / "risks").glob("*.md")),
    ]
    broken = []
    for path in paths:
        for target in re.findall(
            r"\]\(([^)#\s]+)(?:#[^)]*)?\)", path.read_text(encoding="utf-8")
        ):
            if ":" in target or target.startswith("/"):
                continue
            if not (path.parent / target).exists():
                broken.append(f"{path.relative_to(ROOT)}: {target}")
    assert not broken, broken
