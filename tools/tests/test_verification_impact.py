"""Advisory impact must retain unknowns and distinguish link strength."""

import json
from pathlib import Path

import pytest

from forge_dev_tools.verification_impact import analyze_impact

SHA = "a" * 40


def test_direct_api_source_and_family_associations_are_distinct(tmp_path: Path) -> None:
    _fixture(tmp_path)
    report = analyze_impact(tmp_path, [], ["src/box.py", "src/backend/unmapped.py"])
    assert report["seed_ids"] == ["primitives3d.box"]
    assert report["unmapped_sources"] == ["src/backend/unmapped.py"]
    assert report["selection_authorized"] is False
    assert {row["id"] for row in report["explicit"]} == {
        "primitives3d.box",
        "VER-API",
        "TEST-API",
    }
    assert {row["id"] for row in report["family_advisory"]} == {
        "SPEC-BOX",
        "BKS-SC-BOX",
        "VER-NATIVE",
        "TEST-NATIVE",
    }
    assert {row["id"]: row["relationship"] for row in report["tests"]} == {
        "TEST-API": "explicit",
        "TEST-NATIVE": "family_advisory",
    }
    assert report["evidence_state"] == "diagnostic"


def test_functional_requirement_and_backend_links_are_explicit(tmp_path: Path) -> None:
    _fixture(tmp_path)
    report = analyze_impact(tmp_path, ["REQ-001", "SPEC-MISSING"], [])
    assert report["unmapped_ids"] == ["SPEC-MISSING"]
    assert {row["id"] for row in report["explicit"]} == {
        "REQ-001",
        "SPEC-BOX",
        "BKS-SC-BOX",
        "VER-NATIVE",
        "TEST-NATIVE",
    }
    assert {row["id"] for row in report["family_advisory"]} == {
        "primitives3d.box",
        "VER-API",
        "TEST-API",
    }
    assert any(
        edge == {"from": "SPEC-BOX", "to": "BKS-SC-BOX", "relation": "realizes"}
        for edge in report["relationships"]
    )


def test_dhf_requirement_source_is_not_the_legacy_path(tmp_path: Path) -> None:
    _fixture(tmp_path)
    path = tmp_path / "docs/specifications.json"
    data = path.read_text().replace("docs/specifications/", "docs/dhf/specifications/")
    path.write_text(data)
    report = analyze_impact(tmp_path, [], ["docs/dhf/requirements/README.md"])
    assert report["seed_ids"] == ["REQ-001"]
    assert report["unmapped_sources"] == []
    legacy = analyze_impact(tmp_path, [], ["docs/requirements.md"])
    assert legacy["unmapped_sources"] == ["docs/requirements.md"]


def test_test_source_only_returns_its_exact_declaration(tmp_path: Path) -> None:
    _fixture(tmp_path)
    report = analyze_impact(tmp_path, [], ["tests/test_box.py"])
    assert report["seed_ids"] == ["TEST-API"]
    assert not report["family_advisory"]
    assert report["tests"][0]["verifies"] == ["VER-API"]
    assert report["tests"][0]["cases"][0]["status"] == "passed"


def test_missing_and_stale_evidence_are_not_inferred(tmp_path: Path) -> None:
    _fixture(tmp_path)
    path = tmp_path / "tests/verification.json"
    original = json.loads(path.read_text())
    path.unlink()
    report = analyze_impact(tmp_path, ["primitives3d.box"], [])
    assert report["evidence_state"] == "unavailable"
    assert report["tests"] == []
    assert any(row["id"] == "VER-API" for row in report["explicit"])
    original["source_sha"] = "b" * 40
    path.write_text(json.dumps(original))
    with pytest.raises(ValueError, match="Stale"):
        analyze_impact(tmp_path, ["primitives3d.box"], [])


@pytest.mark.parametrize(
    "filename", ["../box.py", "/box.py", "src//box.py", "src\\box.py"]
)
def test_query_requires_exact_repository_paths(tmp_path: Path, filename: str) -> None:
    _fixture(tmp_path)
    with pytest.raises(ValueError, match="repository-relative"):
        analyze_impact(tmp_path, [], [filename])


def test_geometry_implementation_and_unknown_backend_are_not_confused(
    tmp_path: Path,
) -> None:
    _fixture(tmp_path)
    data = json.loads((tmp_path / "docs/modeling.json").read_text())
    data["geometry_types"] = [{"concept": "geometry.faces", "source": "src/faces.py"}]
    _write(tmp_path, "docs/modeling.json", data)
    report = analyze_impact(tmp_path, [], ["src/faces.py", "src/backend/faces.py"])
    assert report["seed_ids"] == ["geometry.faces"]
    assert report["unmapped_sources"] == ["src/backend/faces.py"]
    assert report["tests"] == []


def _fixture(root: Path) -> None:
    header = {"schema": 1, "step": "step0087"}
    _write(root, "manifest.json", {"step": "step0087", "source_sha": SHA})
    _write(
        root,
        "docs/modeling.json",
        {
            **header,
            "operations": [
                {"id": "primitives3d.box", "implementation": [{"source": "src/box.py"}]}
            ],
        },
    )
    _write(
        root,
        "docs/specifications.json",
        {
            **header,
            "families": [
                {
                    "source": "docs/specifications/box.yml",
                    "api": ["primitives3d.box"],
                    "specifications": [{"id": "SPEC-BOX", "refines": ["REQ-001"]}],
                }
            ],
            "backends": [
                {
                    "id": "BKS-SC-BOX",
                    "source": "docs/specifications/backends/box.yml",
                    "realizes": ["SPEC-BOX"],
                }
            ],
            "verifications": [
                {
                    "id": "VER-API",
                    "source": "docs/verification/box.yml",
                    "verifies": ["primitives3d.box"],
                },
                {
                    "id": "VER-NATIVE",
                    "source": "docs/verification/box.yml",
                    "verifies": ["BKS-SC-BOX"],
                },
            ],
        },
    )
    _write(
        root,
        "tests/verification.json",
        {
            **header,
            "source_sha": SHA,
            "exploratory": True,
            "source_clean": True,
            "tests": [
                {
                    "id": "TEST-API",
                    "source": "tests/test_box.py",
                    "verifies": ["VER-API"],
                    "cases": [
                        {"nodeid": "tests/test_box.py::test_box", "status": "passed"}
                    ],
                },
                {
                    "id": "TEST-NATIVE",
                    "source": "tests/native/test_box.py",
                    "verifies": ["VER-NATIVE"],
                    "cases": [],
                },
            ],
        },
    )


def _write(root: Path, relative: str, data: dict) -> None:
    path = root / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data), encoding="utf-8")
