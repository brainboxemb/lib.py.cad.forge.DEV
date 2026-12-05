"""Trusted renderer consumes data only, independent of the active CAD package."""

import json
import subprocess
from pathlib import Path

from forge_dev_tools.pages.generator import SiteGenerator, _modeling_pages
from forge_dev_tools.pages.git_source import GitSource

STEP = "step0087"
SOURCE = "a" * 40
BUILD = "b" * 40


def test_exact_candidate_evidence_renders_combined_page_and_matrix(
    tmp_path: Path, monkeypatch
) -> None:
    artifacts = _artifacts()
    reader = GitSource(tmp_path)
    monkeypatch.setattr(reader, "read", lambda ref, path: artifacts[path])
    generator = SiteGenerator(reader, "owner/repo")
    data = generator._modeling_data(
        BUILD, STEP, set(artifacts), head=None, candidate=True
    )
    assert data is not None
    assert not _modeling_pages(tmp_path, data)
    assert not (tmp_path / "modeling-guide").exists()
    page = (tmp_path / "specifications/features/shell/index.md").read_text(
        encoding="utf-8"
    )
    assert page.index("## Expected behavior") < page.index("API definition")
    assert page.index("API definition") < page.index("Backend specification")
    assert "shell(thickness, *, open=Faces.TOP)" in page
    assert "Faces.INNER_BOTTOM" in page
    assert "BKS-SC-SHELL" in page
    assert "TEST-SHELL" in page
    assert f"/blob/{SOURCE}/tests/test_shell.py#L12" in page
    assert f"/blob/{BUILD}/{STEP}/tests/backend.xml" in page
    assert "Evidence: **Unmapped**." in page
    assert "2 verification obligations" in page
    assert 'forge-record "ver-shell" "Measure the resulting body"' in page
    assert '"Forge native" "ok" "1 passed"' in page
    assert 'forge-record "ver-unmapped" "Unmapped"' in page
    assert '"Forge native" "unknown" "Unmapped"' in page
    assert "\n# Shell\n" not in page
    assert "### Measure the resulting body" not in page
    assert "API definition — signatures, parameters and examples" in page
    assert page.index("## Shell") < page.index("## Expected behavior")
    assert "[`BKS-SC-SHELL`](#bks-sc-shell)" in page
    assert "#### solidcraft · Shell {#bks-sc-shell}" in page
    matrix = (tmp_path / "specifications/verification-matrix/index.md").read_text(
        encoding="utf-8"
    )
    assert f"Qualified source: `{SOURCE}`" in matrix
    assert "Candidate — passed; not an accepted release" in matrix
    assert "#ver-shell" in matrix
    assert "| 1 | passed: 1 |" in matrix
    assert "| Unmapped | — |" in matrix
    api = (tmp_path / "api/_index.md").read_text(encoding="utf-8")
    assert "SPEC-SHELL" not in api
    assert "TEST-SHELL" not in api


def test_missing_old_evidence_and_stale_results_do_not_appear_as_passed(
    tmp_path: Path, monkeypatch
) -> None:
    artifacts = _artifacts()
    reader = GitSource(tmp_path)
    monkeypatch.setattr(reader, "read", lambda ref, path: artifacts[path])
    generator = SiteGenerator(reader, "owner/repo")
    report_path = f"{STEP}/tests/verification.json"
    report = json.loads(artifacts[report_path])
    report["source_sha"] = "c" * 40
    artifacts[report_path] = json.dumps(report)
    data = generator._modeling_data(
        BUILD, STEP, set(artifacts), head=None, candidate=True
    )
    assert data is not None
    assert "verification" not in data
    _modeling_pages(tmp_path, data)
    page = (tmp_path / "specifications/features/shell/index.md").read_text()
    assert "Stale or incompatible test evidence" in page
    assert "Evidence: **Mapping unavailable**." in page
    assert "TEST-SHELL" not in page
    matrix = (tmp_path / "specifications/verification-matrix/index.md").read_text()
    assert "Stale or incompatible test evidence" in matrix
    assert "passed: 1" not in matrix
    del artifacts[f"{STEP}/docs/specifications.json"]
    data = generator._modeling_data(
        BUILD, STEP, set(artifacts), head=None, candidate=True
    )
    assert data is not None
    assert "specifications" not in data
    old = tmp_path / "old"
    _modeling_pages(old, data)
    assert (old / "api/_index.md").is_file()
    assert not (old / "specifications").exists()


def test_matrix_identifies_retained_stale_source(tmp_path: Path, monkeypatch) -> None:
    artifacts = _artifacts()
    reader = GitSource(tmp_path)
    monkeypatch.setattr(reader, "read", lambda ref, path: artifacts[path])
    monkeypatch.setattr(reader, "revision", lambda ref: ref)
    generator = SiteGenerator(reader, "owner/repo")
    monkeypatch.setattr(generator, "_matches_step", lambda *args: False)
    data = generator._modeling_data(BUILD, STEP, set(artifacts), head="d" * 40)
    assert data is not None
    _modeling_pages(tmp_path, data)
    matrix = (tmp_path / "specifications/verification-matrix/index.md").read_text()
    assert f"Qualified source: `{SOURCE}`" in matrix
    assert "Qualification: **passed (stale)**" in matrix
    assert "| 1 | passed: 1 |" in matrix


def test_specification_input_changes_mark_evidence_stale(tmp_path: Path) -> None:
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

    (tmp_path / "step.txt").write_text(STEP + "\n", encoding="utf-8")
    inputs = [
        tmp_path / "docs/specifications/family.yml",
        tmp_path / "docs/verification/family.yml",
    ]
    for path in inputs:
        path.parent.mkdir(parents=True)
        path.write_text("initial: true\n", encoding="utf-8")
    qualified = commit("qualified")
    (tmp_path / "plan.md").write_text("ordinary planning notes", encoding="utf-8")
    planning = commit("planning")
    assert generator._matches_step(STEP, qualified, planning, False)
    for path in inputs:
        path.write_text("initial: false\n", encoding="utf-8")
        changed = commit("changed contract")
        assert not generator._matches_step(STEP, qualified, changed, False)
        path.write_text("initial: true\n", encoding="utf-8")
        restored = commit("restored contract")
        assert generator._matches_step(STEP, qualified, restored, False)


def _artifacts() -> dict[str, str]:
    header = {"schema": 1, "step": STEP}
    modeling = {
        **header,
        "operations": [
            {
                "id": "features.shell",
                "name": "shell",
                "categories": [{"id": "features", "title": "Features"}],
                "description": "Inward wall.",
                "syntax": "shell(thickness, *, open=Faces.TOP)",
                "parameters": [
                    {"name": "open", "type": "Faces", "description": "Opening."}
                ],
                "returns": "Shape",
                "return_description": "Shelled body.",
                "examples": [{"name": "Shell", "code": "body.shell(2)"}],
                "support": {"Frontend": "available"},
                "evidence": {},
            }
        ],
        "geometry_types": [
            {
                "concept": "geometry.faces",
                "name": "Faces",
                "value_type": "enum",
                "description": "Exact face selector.",
                "members": [],
                "values": [{"name": "INNER_BOTTOM", "value": "inner_bottom"}],
                "usage": [],
            }
        ],
    }
    specs = {
        **header,
        "families": [
            {
                "key": "features/shell",
                "title": "Shell",
                "api": ["features.shell", "geometry.faces"],
                "specifications": [
                    {"id": "SPEC-SHELL", "statement": "One closed material body."}
                ],
            }
        ],
        "backends": [
            {
                "id": "BKS-SC-SHELL",
                "backend": "solidcraft",
                "realizes": ["SPEC-SHELL"],
                "statement": "Execute native shell.",
            }
        ],
        "verifications": [
            {
                "id": "VER-SHELL",
                "title": "Measure the resulting body",
                "verifies": ["BKS-SC-SHELL"],
                "owner": "integration.forge",
                "method": "Measure body.",
                "criteria": ["One closed body."],
            },
            {
                "id": "VER-UNMAPPED",
                "verifies": ["SPEC-SHELL"],
                "owner": "integration.forge",
                "method": "Check separate behavior.",
                "criteria": ["Explicit proof."],
            },
        ],
    }
    report = {
        **header,
        "source_sha": SOURCE,
        "source_clean": True,
        "exploratory": False,
        "tests": [
            {
                "id": "TEST-SHELL",
                "source": "tests/test_shell.py",
                "line": 12,
                "verifies": ["VER-SHELL"],
                "cases": [
                    {
                        "nodeid": "tests/test_shell.py::test_shell",
                        "status": "passed",
                        "report": "tests/backend.xml",
                    }
                ],
            }
        ],
    }
    return {
        f"{STEP}/manifest.json": json.dumps({"source_sha": SOURCE, "result": "passed"}),
        f"{STEP}/docs/modeling.json": json.dumps(modeling),
        f"{STEP}/docs/specifications.json": json.dumps(specs),
        f"{STEP}/tests/verification.json": json.dumps(report),
        f"{STEP}/tests/backend.xml": "<testsuite/>",
    }
