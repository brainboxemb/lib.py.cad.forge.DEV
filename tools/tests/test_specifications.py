"""Specification sources, combined reading view and provenance boundaries."""

import base64
import json
from pathlib import Path

import pytest

from forge_dev_tools.documentation import generate
from forge_dev_tools.modeling_api import load_contract, specification_api_ids
from forge_dev_tools.modeling_render import render_reference
from forge_dev_tools.pages.generator import SiteGenerator, _modeling_pages
from forge_dev_tools.pages.git_source import GitSource
from forge_dev_tools.pages.specification_preview import render_preview
from forge_dev_tools.specifications import generate_specifications, load_specifications
from forge_dev_tools.verification_links import declarations

ROOT = Path(__file__).resolve().parents[2]


def test_box_combined_page_reuses_actual_api(tmp_path: Path) -> None:
    operations = load_contract(ROOT)
    generate_specifications(ROOT, tmp_path, specification_api_ids(ROOT, operations))
    spec_path = tmp_path / "specifications.json"
    specs = json.loads(spec_path.read_text(encoding="utf-8"))
    docs = tmp_path / "docs"
    generate(ROOT, docs)
    data = json.loads((docs / "modeling.json").read_text(encoding="utf-8"))
    data["specifications"] = specs
    box = next(op for op in data["operations"] if op["id"] == "primitives3d.box")
    family = tmp_path / "specifications/primitives3d/box/index.md"
    _modeling_pages(tmp_path, data)
    page = family.read_text(encoding="utf-8")
    assert page.index("## Expected behavior") < page.index("API definition")
    assert page.index("API definition") < page.index("Backend specification")
    assert page.index("Backend specification") < page.index("## Verification evidence")
    assert box["syntax"] in page
    assert "SPEC-BOX-GEOMETRY" in page
    assert "BKS-SC-BOX-PLACEMENT" in page
    assert "VER-SC-BOX-ANCHOR-EDIT" in page
    assert "Evidence: **Mapping unavailable**." in page
    assert "../../../api/" in page
    assert "[Box](box/)" in (
        tmp_path / "specifications/primitives3d/_index.md"
    ).read_text(encoding="utf-8")
    api = tmp_path / "api/_index.md"
    assert "SPEC-BOX-GEOMETRY" not in api.read_text(encoding="utf-8")
    assert "VER-BOX" not in render_reference(data)
    assert "operations" not in specs
    box["syntax"] = "Box(length, width, height, *, anchor=Anchor.BOTTOM)"
    _modeling_pages(tmp_path, data)
    assert box["syntax"] in family.read_text(encoding="utf-8")
    assert box["syntax"] in api.read_text(encoding="utf-8")


def test_configuration_reader_starts_with_exact_example(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    generate(ROOT, docs)
    data = json.loads((docs / "modeling.json").read_text(encoding="utf-8"))
    data["specifications"] = json.loads(
        (docs / "specifications.json").read_text(encoding="utf-8")
    )
    assert _modeling_pages(tmp_path, data)
    guide = (tmp_path / "modeling-guide/index.md").read_text(encoding="utf-8")
    assert "Create two sizes of the same plate" in guide
    assert "../specifications/features/configuration/" in guide
    card = next(line for line in guide.splitlines() if "forge-route " in line)
    assert "\\n" not in card
    assert "not a second body." in card
    assert "model.configure(" not in guide
    assert "TEST-" not in guide
    assert "SPEC-" not in guide
    page = (tmp_path / "specifications/features/configuration/index.md").read_text(
        encoding="utf-8"
    )
    assert page.index("Create two sizes of the same plate") < page.index(
        "## Expected behavior"
    )
    assert page.index("## Expected behavior") < page.index("## Verification evidence")
    assert "model.configure(" in page
    assert 'forge-size-example "Medium" "80 × 20 × 4 mm"' in page
    assert '"Small" "60 × 20 × 4 mm"' in page
    assert "SPEC-CONFIG-ROWS" in page
    assert 'forge-record "ver-config-unrelated-parameter"' in page
    assert "Evidence: **Mapping unavailable**." in page
    assert "### Reject unrelated parameters" not in page
    assert "forge-variant-previews" not in page
    assert "[Modeling Guide](../../../modeling-guide/)" in page


@pytest.mark.parametrize(
    ("guide", "message"),
    [
        ("guide: []", "Invalid family guide"),
        ("guide: {unknown: value}", "Unknown family guide field"),
        ("guide: {overview: 5}", "Missing overview"),
        (
            "guide: {example_api: primitives3d.sphere}",
            "Guide example API is not linked",
        ),
    ],
)
def test_invalid_reader_guide(tmp_path: Path, guide: str, message: str) -> None:
    root = tmp_path / "docs/specifications"
    root.mkdir(parents=True)
    (root / "box.yml").write_text(
        "title: Box\napi: [primitives3d.box]\n"
        + guide
        + "\nspecifications:\n  - id: SPEC-BOX\n    statement: Box.\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match=message):
        load_specifications(tmp_path, {"primitives3d.box", "primitives3d.sphere"})


def test_no_specification_is_valid_for_old_snapshots(tmp_path: Path) -> None:
    assert load_specifications(tmp_path, {"primitives3d.box"}) is None
    target = tmp_path / "specifications.json"
    target.write_text("stale", encoding="utf-8")
    generate_specifications(tmp_path, tmp_path, {"primitives3d.box"})
    assert not target.exists()


@pytest.mark.parametrize(
    ("source", "message"),
    [
        ("api: [unknown.api]\n", "Unknown api targets"),
        ("api: [primitives3d.box]\n", "Duplicate ID"),
        ("api: [primitives3d.box]\n", "Invalid SPEC ID"),
        ("api: [primitives3d.box]\n", "Unknown refines targets"),
    ],
)
def test_invalid_functional_metadata(tmp_path: Path, source: str, message: str) -> None:
    root = tmp_path / "docs/specifications/primitives3d"
    root.mkdir(parents=True)
    records = "  - id: SPEC-BOX\n    statement: Box.\n"
    if message == "Duplicate ID":
        records += records
    elif message == "Invalid SPEC ID":
        records = records.replace("SPEC-BOX", "box")
    elif message == "Unknown refines targets":
        records += "    refines: [REQ-999]\n"
    (root / "box.yml").write_text(
        "title: Box\n" + source + "specifications:\n" + records, encoding="utf-8"
    )
    with pytest.raises(ValueError, match=message):
        load_specifications(tmp_path, {"primitives3d.box"})


def test_dangling_verification_is_rejected(tmp_path: Path) -> None:
    root = tmp_path / "docs/specifications"
    root.mkdir(parents=True)
    (root / "box.yml").write_text(
        "title: Box\napi: [primitives3d.box]\n"
        "specifications:\n  - id: SPEC-BOX\n    statement: Box.\n",
        encoding="utf-8",
    )
    verification = tmp_path / "docs/verification"
    verification.mkdir()
    (verification / "box.yml").write_text(
        "verifications:\n  - id: VER-BOX\n    verifies: [SPEC-MISSING]\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="Unknown verifies targets"):
        load_specifications(tmp_path, {"primitives3d.box"})


def test_pages_never_substitute_other_step_specifications(
    tmp_path, monkeypatch
) -> None:
    step = "step0086"
    build = "b" * 40
    source = "a" * 40
    prefix = f"{step}/docs/"
    artifacts = {
        f"{prefix}modeling.json": json.dumps(
            {"schema": 1, "step": step, "operations": []}
        ),
        f"{step}/manifest.json": json.dumps({"source_sha": source, "result": "passed"}),
    }
    reader = GitSource(tmp_path)
    monkeypatch.setattr(reader, "read", lambda ref, path: artifacts[path])
    generator = SiteGenerator(reader, "owner/repo")
    data = generator._modeling_data(
        build, step, set(artifacts), head=None, candidate=True
    )
    assert data is not None
    assert "specifications" not in data
    path = f"{prefix}specifications.json"
    artifacts[path] = json.dumps({"schema": 1, "step": "step0085", "families": []})
    with pytest.raises(ValueError, match="Invalid specification evidence metadata"):
        generator._modeling_data(build, step, set(artifacts), head=None, candidate=True)
    artifacts[path] = json.dumps({"schema": 1, "step": step, "families": []})
    data = generator._modeling_data(
        build, step, set(artifacts), head=None, candidate=True
    )
    assert data is not None
    assert data["source_sha"] == source
    assert data["specifications"]["step"] == step


def test_candidate_preview_uses_only_exact_evidence(tmp_path: Path) -> None:
    evidence = tmp_path / "evidence"
    docs = evidence / "docs"
    generate(ROOT, docs)
    specs = json.loads((docs / "specifications.json").read_text(encoding="utf-8"))
    step = specs["step"]
    source = "a" * 40
    tests = declarations(ROOT, {item["id"] for item in specs["verifications"]})
    for test in tests:
        test["cases"] = [
            {"nodeid": f"{test['source']}::{test['function']}", "status": "passed"}
        ]
    report = {
        "schema": 1,
        "step": step,
        "source_sha": source,
        "source_clean": True,
        "exploratory": True,
        "tests": tests,
    }
    (evidence / "tests").mkdir()
    (evidence / "tests/verification.json").write_text(json.dumps(report))
    (evidence / "manifest.json").write_text(
        json.dumps({"step": step, "source_sha": source, "result": "passed"})
    )
    png = base64.b64decode(
        "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8A"
        "AwMCAO+a/V0AAAAASUVORK5CYII="
    )
    variants = evidence / "examples/configured_body"
    variants.mkdir(parents=True)
    for name in ("preview-medium.png", "preview-small.png"):
        (variants / name).write_bytes(png)
    out = tmp_path / "preview"
    render_preview(ROOT, out, source, "owner/repo", evidence=evidence, run_id=123)
    config = out / "specifications/features/configuration"
    assert (config / "preview-medium.png").read_bytes() == png
    assert (config / "preview-small.png").read_bytes() == png
    assert "forge-variant-previews" in (config / "index.md").read_text()
    page = out / "specifications/primitives3d/box/index.md"
    rendered = page.read_text(encoding="utf-8")
    assert "TEST-BOX-NATIVE-GEOMETRY" in rendered
    assert "| passed |" in rendered
    assert "Diagnostic evidence only" in rendered
    assert "actions/runs/123" in (out / "_index.md").read_text(encoding="utf-8")
    stale = tmp_path / "stale"
    render_preview(ROOT, stale, "b" * 40, "owner/repo", evidence=evidence, run_id=123)
    rendered = (stale / "specifications/primitives3d/box/index.md").read_text(
        encoding="utf-8"
    )
    assert "TEST-BOX-NATIVE-GEOMETRY" in rendered
    assert "Declared; no collected cases" in rendered
    assert "| passed |" not in rendered
    assert "no executed test evidence" in rendered
    assert "actions/runs/123" not in (stale / "_index.md").read_text(encoding="utf-8")
    assert not (
        stale / "specifications/features/configuration/preview-medium.png"
    ).exists()


def test_shell_and_hole_pages_use_existing_api_and_geometry(tmp_path: Path) -> None:
    docs = tmp_path / "docs"
    generate(ROOT, docs)
    data = json.loads((docs / "modeling.json").read_text(encoding="utf-8"))
    data["specifications"] = json.loads(
        (docs / "specifications.json").read_text(encoding="utf-8")
    )
    _modeling_pages(tmp_path, data)
    shell = tmp_path / "specifications/features/shell/index.md"
    hole = tmp_path / "specifications/primitives3d/hole-composition/index.md"
    shell_text = shell.read_text(encoding="utf-8")
    hole_text = hole.read_text(encoding="utf-8")
    assert "SPEC-SHELL-FACE-LINEAGE" in shell_text
    assert "Faces.INNER_BOTTOM" in shell_text
    assert "Faces.RIM_TOP" in shell_text
    assert "#### Faces {#geometry-faces}" in shell_text
    assert "#### Edges {#geometry-edges}" in shell_text
    assert "geometry-anchor" not in shell_text
    assert "SPEC-HOLE-COPY-IDENTITY" in hole_text
    assert "VER-SC-HOLE-NATIVE-SEATS" in hole_text
    assert "primitives3d-hole-copy" in hole_text
    assert "SPEC-SHELL" not in (tmp_path / "api/_index.md").read_text()
    faces = next(item for item in data["geometry_types"] if item["name"] == "Faces")
    faces["description"] = "Updated face contract text."
    _modeling_pages(tmp_path, data)
    assert faces["description"] in shell.read_text(encoding="utf-8")
    assert faces["description"] in (tmp_path / "api/geometry/faces/index.md").read_text(
        encoding="utf-8"
    )


def test_matrix_distinguishes_unmapped_not_collected_and_observed(
    tmp_path: Path,
) -> None:
    docs = tmp_path / "docs"
    generate(ROOT, docs)
    data = json.loads((docs / "modeling.json").read_text(encoding="utf-8"))
    specs = json.loads((docs / "specifications.json").read_text(encoding="utf-8"))
    data["specifications"] = specs
    data["verification"] = {
        "exploratory": True,
        "source_clean": True,
        "tests": [
            {
                "id": "TEST-HOLE-COPY-IDENTITY",
                "verifies": ["VER-HOLE-COPY-IDENTITY"],
                "cases": [
                    {"nodeid": "a", "status": "passed"},
                    {"nodeid": "b", "status": "skipped"},
                ],
            },
            {
                "id": "TEST-SHELL-NATIVE-RIM",
                "verifies": ["VER-SHELL-NATIVE-RIM"],
                "cases": [],
            },
        ],
    }
    _modeling_pages(tmp_path, data)
    matrix = (tmp_path / "specifications/verification-matrix/index.md").read_text(
        encoding="utf-8"
    )
    assert "Diagnostic evidence only" in matrix
    rows = {
        row.split("|")[1].strip(): row
        for row in matrix.splitlines()
        if row.startswith("| VER-")
    }
    assert "SPEC-HOLE-COPY-IDENTITY" in rows["VER-HOLE-COPY-IDENTITY"]
    assert "#ver-hole-copy-identity" in rows["VER-HOLE-COPY-IDENTITY"]
    assert "| 1 | passed: 1, skipped: 1 |" in rows["VER-HOLE-COPY-IDENTITY"]
    assert "| 1 | not collected (logical test): 1 |" in rows["VER-SHELL-NATIVE-RIM"]
    family = (
        tmp_path / "specifications/primitives3d/hole-composition/index.md"
    ).read_text(encoding="utf-8")
    assert "1 passed, 1 skipped" in family
    shell = (tmp_path / "specifications/features/shell/index.md").read_text(
        encoding="utf-8"
    )
    assert "1 not collected" in shell
    assert "| Unmapped | — |" in rows["VER-SC-BOX-ANCHOR-EDIT"]
    del data["verification"]
    _modeling_pages(tmp_path, data)
    unavailable = (tmp_path / "specifications/verification-matrix/index.md").read_text(
        encoding="utf-8"
    )
    assert "| Unavailable | — |" in unavailable
    assert "| Unmapped |" not in unavailable
