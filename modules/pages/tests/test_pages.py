import json
import subprocess
from pathlib import Path

import pytest

from forge_dev_tools.modeling_render import render_cheatsheet, render_reference
from forge_dev_tools.pages.generator import SiteGenerator, _modeling_pages
from forge_dev_tools.pages.git_source import GitSource
from forge_dev_tools.pages.test_reports import TestReport as JUnitReport
from forge_dev_tools.pages.test_reports import coverage_percent


def test_junit_totals() -> None:
    report = JUnitReport.parse(
        '<testsuites><testsuite tests="4" failures="1" errors="1" skipped="1" time="1.5">'
        '<testcase classname="a" name="success" time="0.1"/>'
        '<testcase name="fail"><failure>actual failure</failure></testcase>'
        '<testcase name="error"><error>setup error</error></testcase>'
        '<testcase name="skip"><skipped message="not configured"/></testcase>'
        "</testsuite></testsuites>"
    )
    assert report.passed == 1
    assert report.failures == report.errors == report.skipped == 1
    assert report.seconds == 1.5
    assert [case.status for case in report.cases] == [
        "passed",
        "failed",
        "error",
        "skipped",
    ]
    assert report.cases[1].detail == "actual failure"


def test_coverage() -> None:
    assert coverage_percent('<coverage line-rate="0.925"/>') == "92.5%"
    assert coverage_percent("<coverage/>") == "Unavailable"


def test_step_model_results_image_first(tmp_path: Path, monkeypatch) -> None:
    step = "step0005"
    source = "a" * 40
    build = "b" * 40
    prefix = f"{step}/examples/"
    models = {
        f"{prefix}model.py": "from forge import Box\nmodel = Box(1, 2, 3)",
        f"{prefix}join/model.py": "model = a + b",
        f"{prefix}unsupported_sphere/model.py": "from forge import Sphere",
        f"{step}/README.md": "# Step",
    }
    manifest = {
        "source_sha": source,
        "result": "passed",
        "gates": {"backend": "passed"},
    }
    artifacts = {
        f"{step}/manifest.json": json.dumps(manifest),
        f"{prefix}single_box/ir.json": "{}",
        f"{prefix}single_box/preview.png": "",
        f"{prefix}join/preview.png": "",
        f"{prefix}join/model.sc": "",
        f"{prefix}join/verification.json": json.dumps(
            {"result": "passed", "observed": {"volume_mm3": 3700, "body_count": 1}}
        ),
        f"{prefix}join/session.md": "native session",
        f"{prefix}stub_join/execution.json": "{}",
        f"{prefix}unsupported_sphere/diagnostic.json": "{}",
    }
    reader = GitSource(tmp_path)
    monkeypatch.setattr(reader, "revision", lambda ref: ref)
    monkeypatch.setattr(reader, "files", lambda ref: list(models))
    monkeypatch.setattr(
        reader,
        "read",
        lambda ref, path: (models if ref == source else artifacts)[path],
    )
    generator = SiteGenerator(reader, "owner/repo")
    generator._step(step, source, build, set(models), set(artifacts), tmp_path)
    page = (tmp_path / "steps" / step / "_index.md").read_text(encoding="utf-8")
    assert page.index("## Model results") < page.index("## Qualification checks")
    assert page.index("### Single box") < page.index("### Join")
    assert page.index("### Join") < page.index("### Unsupported sphere")
    assert page.count("### Join") == 1
    assert "### Stub join" not in page
    assert "### [examples/" not in page
    preview = (
        f"https://raw.githubusercontent.com/owner/repo/{build}/{prefix}join/preview.png"
    )
    assert f"[![Join — native preview]({preview})]({preview})" in page
    assert page.index(preview) < page.index("Geometry verification: **passed**")
    assert "Volume: 3700 mm³. Bodies: 1." in page
    assert (
        f"[Model source](https://github.com/owner/repo/blob/{source}/{prefix}join/model.py)"
        in page
    )
    assert (
        f"[Simulated execution](https://github.com/owner/repo/blob/{build}/{prefix}stub_join/execution.json)"
        in page
    )
    assert page.count(" — native preview]") == 2
    assert "[Diagnostic]" in page
    assert "## Raw evidence" in page


def test_step_documents_route_exact_evidence(tmp_path: Path, monkeypatch) -> None:
    step = "step0095"
    source = "a" * 40
    build = "b" * 40
    prefix = f"{step}/examples/"
    valid = ("single_box/ir.json", "new_model/execution.json", "stub_new/trace.json")
    missing = ("absent/ir.json", "wrong_step/ir.json", "../secret.json", "a/%2e/file")
    links = "".join(f"[Evidence](../examples/{target})\n" for target in valid + missing)
    untouched = (
        "[External](https://example.com/../examples/other)\n"
        "[Guide](../guide/)\n"
        "````python\n"
        "```\n"
        "[Code](../examples/new_model/execution.json)\n"
        "````\n"
        "~~~text\n"
        "[Code](../examples/new_model/execution.json)\n"
        "~~~\n"
    )
    text = links + untouched
    artifacts = {
        f"{step}/manifest.json": json.dumps({"source_sha": source, "result": "passed"}),
        f"{step}/docs/concepts.md": text,
        f"{step}/docs/reference.md": text,
        **{prefix + target: "{}" for target in valid},
        "step0094/examples/wrong_step/ir.json": "{}",
    }
    reader = GitSource(tmp_path)
    monkeypatch.setattr(reader, "revision", lambda ref: ref)
    monkeypatch.setattr(reader, "files", lambda ref: ["step.txt"])
    monkeypatch.setattr(reader, "read", lambda ref, path: artifacts[path])
    generator = SiteGenerator(reader, "owner/repo")
    generator._step(step, source, build, set(), set(artifacts), tmp_path)
    expected = "".join(
        f"[Evidence](https://github.com/owner/repo/blob/{build}/{prefix}{target})\n"
        for target in valid
    )
    expected += "Evidence — evidence unavailable.\n" * len(missing) + untouched
    for name in ("concepts", "reference"):
        page = (tmp_path / "steps" / step / name / "index.md").read_text(
            encoding="utf-8"
        )
        assert expected.rstrip() in page

    generator._step(
        step, source, build, set(), set(artifacts), tmp_path, candidate=True
    )
    for name in ("concepts", "reference"):
        page = (tmp_path / "steps" / step / name / "index.md").read_text(
            encoding="utf-8"
        )
        assert text.rstrip() in page
        assert "evidence unavailable." not in page


def test_evidence_links_preserve_line_endings(tmp_path: Path) -> None:
    generator = SiteGenerator(GitSource(tmp_path), "owner/repo")
    step = "step0095"
    build = "b" * 40
    path = f"{step}/examples/new/ir.json"
    text = "[IR](../examples/new/ir.json)\r\n[Missing](../examples/new/absent.json)"
    assert generator._evidence_links(text, step, build, {path}) == (
        f"[IR](https://github.com/owner/repo/blob/{build}/{path})\r\n"
        "Missing — evidence unavailable."
    )


def test_candidate_model_results_use_candidate_evidence(tmp_path: Path) -> None:
    generator = SiteGenerator(GitSource(tmp_path), "owner/repo")
    build = "b" * 40
    evidence = {"step0005/examples/join/preview.png"}
    text = "\n".join(generator._model_results("step0005", None, set(), build, evidence))
    assert f"/{build}/step0005/examples/join/preview.png" in text
    assert "[Model source]" not in text


def test_candidate_model_source_matches_tested_merge(
    tmp_path: Path, monkeypatch
) -> None:
    step = "step0006"
    merge = "a" * 40
    build = "b" * 40
    prefix = f"{step}/examples/"
    models = {
        f"{prefix}cut/model.py": "from forge import Box\nmodel = Box(60, 40, 10) - Box(20, 10, 20)",
        f"{step}/design-log.md": "# Design log",
    }
    manifest_path = f"{step}/manifest.json"
    artifacts = {
        manifest_path: json.dumps({"source_sha": merge, "result": "passed"}),
        f"{prefix}cut/preview.png": "",
    }
    reader = GitSource(tmp_path)
    monkeypatch.setattr(reader, "revision", lambda ref: ref)
    monkeypatch.setattr(reader, "files", lambda ref: list(models))
    monkeypatch.setattr(
        reader, "read", lambda ref, path: (models if ref == merge else artifacts)[path]
    )
    generator = SiteGenerator(reader, "owner/repo")
    page_path = tmp_path / "steps" / step / "_index.md"
    generator._step(step, merge, build, set(), set(artifacts), tmp_path, candidate=True)
    page = page_path.read_text(encoding="utf-8")
    assert page.index("preview.png") < page.index("model = Box(60, 40, 10)")
    assert f"/{merge}/{prefix}cut/model.py" in page
    assert f"/{merge}/{step}/design-log.md" in page
    generator._step(
        step, "c" * 40, build, set(), set(artifacts), tmp_path, candidate=True
    )
    page = page_path.read_text(encoding="utf-8")
    assert "preview.png" in page
    assert "Tested source is unavailable" in page
    assert "model = Box" not in page
    monkeypatch.setattr(reader, "revision", lambda ref: None)
    generator._step(step, merge, build, set(), set(artifacts), tmp_path, candidate=True)
    assert "Tested source is unavailable" in page_path.read_text(encoding="utf-8")


def test_candidate_fetch_does_not_change_checkout(tmp_path: Path) -> None:
    origin = tmp_path / "origin"
    checkout = tmp_path / "checkout"
    subprocess.run(["git", "init", "-b", "main", str(origin)], check=True)
    subprocess.run(
        ["git", "-C", str(origin), "config", "user.name", "Test"], check=True
    )
    subprocess.run(
        ["git", "-C", str(origin), "config", "user.email", "test@example.invalid"],
        check=True,
    )
    (origin / "model.py").write_text("trusted", encoding="utf-8")
    subprocess.run(["git", "-C", str(origin), "add", "."], check=True)
    subprocess.run(["git", "-C", str(origin), "commit", "-m", "trusted"], check=True)
    subprocess.run(["git", "clone", str(origin), str(checkout)], check=True)
    reader = GitSource(checkout)
    head = reader.revision("HEAD")
    (origin / "model.py").write_text("candidate", encoding="utf-8")
    subprocess.run(["git", "-C", str(origin), "commit", "-am", "candidate"], check=True)
    merge = GitSource(origin).revision("HEAD")
    assert merge is not None
    subprocess.run(
        ["git", "-C", str(origin), "update-ref", "refs/pull/7/merge", merge],
        check=True,
    )
    assert reader.candidate_revision(7, "f" * 40) is None
    assert reader.candidate_revision(7, merge) == merge
    assert reader.read(merge, "model.py") == "candidate"
    assert reader.revision("HEAD") == head
    assert (checkout / "model.py").read_text(encoding="utf-8") == "trusted"


def test_keyword_only_signature_with_enum_default() -> None:
    data = {
        "step": "step0007",
        "operations": [
            {
                "id": "primitives.cylinder",
                "name": "Cylinder",
                "categories": [{"title": "Primitives"}],
                "syntax": "Cylinder(*, d, h, axis=Axis.Z)",
                "description": "Centered cylinder.",
                "examples": [
                    {"name": "Cylinder", "code": "model = Cylinder(d=10, h=20)"}
                ],
            }
        ],
    }
    assert "`Cylinder(*, d, h, axis=Axis.Z)`" in render_cheatsheet(data)


def test_geometry_pages_from_dev_evidence(tmp_path: Path) -> None:
    data = {
        "step": "step0008",
        "operations": [],
        "geometry_types": [
            {
                "name": "Axis",
                "value_type": "enum",
                "description": "Cartesian direction.",
                "members": [],
                "values": [{"name": "X", "value": "X"}],
                "usage": [],
            },
            {
                "name": "Vector",
                "value_type": "dataclass",
                "description": "Cartesian vector.",
                "members": [],
                "fields": [{"name": "x", "type": "float"}],
                "constructor": "Vector(x: float, y: float, z: float)",
                "usage": [],
            },
        ],
    }
    data["operations"] = [
        {
            "id": "primitives.cylinder",
            "name": "Cylinder",
            "categories": [{"id": "primitives", "title": "Primitives"}],
            "description": "Centered cylinder.",
            "syntax": "Cylinder(axis=Axis.Z)",
            "parameters": [
                {"name": "axis", "type": "Axis", "description": "Direction."}
            ],
            "returns": "Shape",
            "return_description": "Cylinder body.",
            "examples": [{"name": "Cylinder", "code": "Cylinder(axis=Axis.Z)"}],
            "support": {"Frontend": "available"},
            "evidence": {},
        }
    ]
    _modeling_pages(tmp_path, data)
    api = tmp_path / "api"
    assert "[Axis](geometry/#geometry-axis)" in (api / "_index.md").read_text()
    assert (
        "[Axis](../geometry/#geometry-axis)"
        in (api / "primitives/_index.md").read_text()
    )
    assert "[Axis](#geometry-axis)" in render_reference(data)
    assert "[Geometry](geometry/)" in (api / "_index.md").read_text()
    geometry = (api / "geometry/_index.md").read_text()
    assert "### Axis {#geometry-axis}" in geometry
    assert "### Vector {#geometry-vector}" in geometry
    assert "Axis.X" in geometry
    assert "Vector(x: float, y: float, z: float)" in geometry
    assert "- [Axis](axis/)" not in geometry
    assert "Axis.X" in (api / "geometry/axis/index.md").read_text()
    assert (
        "Vector(x: float, y: float, z: float)"
        in (api / "geometry/vector/index.md").read_text()
    )


def test_historical_tree_qualification(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-b", "main", str(tmp_path)], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.name", "Test"], check=True
    )
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.email", "test@example.invalid"],
        check=True,
    )
    step = tmp_path / "step0001"
    step.mkdir()
    model = step / "model.py"
    model.write_text("original", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "commit", "-m", "qualified"], check=True
    )
    reader = GitSource(tmp_path)
    original = reader.revision("HEAD")
    (tmp_path / "README.md").write_text("new documentation", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "."], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "commit", "-m", "unrelated"], check=True
    )
    later = reader.revision("HEAD")
    generator = SiteGenerator(reader, "owner/repo")
    assert original != later
    assert generator._matches_step("step0001", original, later, False)
    assert not generator._matches_step("step0001", original, later, True)
    assert not generator._matches_step("missing", original, later, False)
    model.write_text("changed", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-am", "changed"], check=True)
    assert not generator._matches_step(
        "step0001", original, reader.revision("HEAD"), False
    )


def test_cheatsheet_sketch_quoted_name() -> None:
    data = {
        "step": "step0011",
        "operations": [
            {
                "id": "sketch.sketch",
                "name": "Sketch",
                "categories": [{"title": "Sketch"}],
                "syntax": 'Sketch(name="Plate", plane=Plane.XY)',
                "description": "Named sketch.",
                "examples": [{"name": "Sketch", "code": "with Sketch(): pass"}],
            }
        ],
    }
    assert '`Sketch(name="Plate", plane=Plane.XY)`' in render_cheatsheet(data)


def test_nested_logging_stays_with_own_model(tmp_path: Path) -> None:
    generator = SiteGenerator(GitSource(tmp_path), "owner/repo")
    build = "b" * 40
    prefix = "step0014/examples/"
    evidence = {
        f"{prefix}join/preview.png",
        f"{prefix}join/logs/20261201-110000/forge.log",
        f"{prefix}join/logs/20261201-110000/diagnostics.json",
        f"{prefix}join/logs/20261201-110000/solidcraft/session.json",
        f"{prefix}stub_join/logs/20261201-110001/forge.log",
    }
    text = "\n".join(generator._model_results("step0014", None, set(), build, evidence))
    headings = [line for line in text.splitlines() if line.startswith("#")]
    assert headings == ["## Model results", "### Join", "#### Logging"]
    for path in evidence:
        if "/logs/" in path:
            assert f"/{build}/{path}" in text
    assert "No native geometry verification available." in text


def test_planar_move_is_a_transformation(tmp_path: Path) -> None:
    def operation(identifier, category, name, syntax):
        return {
            "id": identifier,
            "name": name,
            "categories": [{"id": category, "title": category.title()}],
            "description": "Operation.",
            "syntax": syntax,
            "parameters": [],
            "returns": "Shape",
            "return_description": "Result.",
            "examples": [{"name": "Example", "code": syntax}],
            "support": {"Frontend": "available"},
            "evidence": {},
        }

    data = {
        "step": "step0019",
        "operations": [
            operation(
                "primitives2d.circle", "primitives2d", "Circle2D", "Circle2D(d=8)"
            ),
            operation(
                "primitives2d.move", "primitives2d", "move", "entity.move(x=0, y=0)"
            ),
            operation(
                "transformations.move",
                "transformations",
                "move",
                "shape.move(x=0, y=0, z=0)",
            ),
        ],
    }
    data["operations"][1]["implementation"] = [
        {"symbol": "forge.frontend.primitives2d.shape.Shape2D.move"}
    ]
    data["operations"][2]["implementation"] = [
        {"symbol": "forge.frontend.primitives3d.shape.Shape.move"}
    ]
    _modeling_pages(tmp_path, data)
    api = tmp_path / "api"
    primitives = (api / "primitives2d/_index.md").read_text()
    transforms = (api / "transformations/_index.md").read_text()
    assert "Circle2D" in primitives
    assert "entity.move(" not in primitives
    assert "### move (2D) {#primitives2d-move}" in transforms
    assert "### move (3D) {#transformations-move}" in transforms
    assert "entity.move(x=0, y=0)" in transforms
    assert "shape.move(x=0, y=0, z=0)" in transforms
    assert "primitives2d-move" in primitives
    assert data["operations"][1]["categories"][0]["id"] == "primitives2d"

    shape = (api / "shape/_index.md").read_text()
    planar = (api / "shape2d/_index.md").read_text()
    assert "../transformations/#transformations-move" in shape
    assert "../transformations/#primitives2d-move" in planar
    assert "entity.move" not in shape
    assert "shape.move" not in planar
    assert "mirror" not in shape
    index = (api / "_index.md").read_text()
    assert "[Shape](shape/)" in index
    assert "[Shape2D](shape2d/)" in index


def test_model_authoring_uses_qualified_snapshot(tmp_path: Path, monkeypatch) -> None:
    reader = GitSource(tmp_path)
    source = "a" * 40
    path = "step0049/model-authoring.md"
    monkeypatch.setattr(reader, "files", lambda ref: [path] if ref == source else [])
    monkeypatch.setattr(reader, "read", lambda ref, path: "Qualified authoring rules")
    generator = SiteGenerator(reader, "owner/repo")
    assert not generator._authoring_page(tmp_path, "step0048", source)
    assert not generator._authoring_page(tmp_path, "step0049", "b" * 40)
    assert not generator._authoring_page(tmp_path, "step0049", None)
    assert generator._authoring_page(tmp_path, "step0049", source)
    page = (tmp_path / "model-authoring/index.md").read_text(encoding="utf-8")
    assert "Qualified authoring rules" in page


@pytest.mark.parametrize(
    "index_path",
    [
        "docs/history/snapshots.json",
        "docs/dhf/history/snapshots.json",
        "modules/archive/data/legacy-snapshots.json",
    ],
)
def test_root_snapshot_preserves_historical_qualification(
    tmp_path: Path, index_path: str
) -> None:
    def git(*args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(tmp_path), *args], text=True
        ).strip()

    git("init", "-b", "dev")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.invalid")
    old = tmp_path / "step0082"
    old.mkdir()
    (old / "README.md").write_text("Historical source")
    git("add", ".")
    git("commit", "-m", "legacy")
    legacy = git("rev-parse", "HEAD")
    tree = git("rev-parse", f"{legacy}:step0082")
    archive = git("commit-tree", tree, "-p", legacy, "-m", "Archive step0082")
    git("branch", "archive/steps", archive)
    git("rm", "-r", "step0082")
    (tmp_path / "step.txt").write_text("step0083\n")
    (tmp_path / "examples").mkdir()
    (tmp_path / "examples/model.py").write_text("model = Box(1, 2, 3)")
    index = tmp_path / index_path
    index.parent.mkdir(parents=True)
    index.write_text(
        json.dumps(
            {
                "schema": 1,
                "archive": "archive/steps",
                "steps": {"step0082": {"commit": archive, "tree": tree}},
            }
        )
    )
    git("add", ".")
    git("commit", "-m", "root")
    active = git("rev-parse", "HEAD")
    generator = SiteGenerator(GitSource(tmp_path), "owner/repo")
    assert generator._matches_step("step0082", legacy, active, False)
    assert generator._step_source(active, "step0082") == archive
    assert generator._step_source(active, "step0083") == active
    page = "\n".join(
        generator._model_results("step0083", active, {"examples/model.py"}, None, set())
    )
    assert f"/{active}/examples/model.py" in page
    assert "model = Box(1, 2, 3)" in page
    (tmp_path / "docs").mkdir(exist_ok=True)
    (tmp_path / "docs/plan.md").write_text("Changed plan")
    git("add", ".")
    git("commit", "-m", "plan")
    assert generator._matches_step("step0083", active, git("rev-parse", "HEAD"), False)
    (tmp_path / "examples/model.py").write_text("changed")
    git("commit", "-am", "changed model")
    assert not generator._matches_step(
        "step0083", active, git("rev-parse", "HEAD"), False
    )


def test_accepted_root_history_and_current_plan(tmp_path: Path) -> None:
    def git(*args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(tmp_path), *args], text=True
        ).strip()

    git("init", "-b", "dev")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.invalid")
    (tmp_path / "step.txt").write_text("step0083\n")
    (tmp_path / "src").mkdir()
    (tmp_path / "src/model.py").write_text("unchanged")
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs/plan.md").write_text("old plan")
    git("add", ".")
    git("commit", "-m", "accepted S83")
    original = git("rev-parse", "HEAD")
    git("tag", "snapshot/step0083")
    git("update-ref", "refs/remotes/origin/main", original)
    (tmp_path / "step.txt").write_text("step0084\n")
    (tmp_path / "docs/plan.md").write_text("current development plan")
    git("commit", "-am", "S84")
    active = git("rev-parse", "HEAD")
    git("update-ref", "refs/remotes/origin/dev", active)
    generator = SiteGenerator(GitSource(tmp_path), "owner/repo")

    assert generator._step_source(active, "step0083") == original
    assert generator._matches_step("step0083", original, active, False)
    assert not generator._matches_step("step0084", original, active, False)
    output = tmp_path / "site"
    generator.generate(output)
    for lane in (output, output / "dev"):
        page = (lane / "guide/plan/index.md").read_text()
        assert "current development plan" in page
        assert "old plan" not in page


def test_history_content_is_independent_of_current_search_source(
    tmp_path: Path, monkeypatch
) -> None:
    head, build = "a" * 40, "b" * 40
    sources = {
        "step0005/README.md": "# Step 0005 — Qualified scope",
        "step0006/README.md": "# Step0006 — Failed scope",
    }
    source_files = set(sources)
    artifacts = {
        "step0005/manifest.json": json.dumps({"source_sha": head, "result": "passed"}),
        "step0005/docs/reference.md": "Qualified current reference.",
        "step0005/docs/concepts.md": "Qualified current concepts.",
        "step0006/manifest.json": json.dumps({"source_sha": head, "result": "failed"}),
        "step0006/docs/reference.md": "Failed candidate reference.",
        "step0005/tests/unit.xml": '<testsuite tests="1" failures="0" errors="0" skipped="0"><testcase name="old_case"/></testsuite>',
    }
    reader = GitSource(tmp_path)

    def revision(ref: str) -> str | None:
        if ref.endswith("/pr"):
            return None
        return build if "/build/" in ref else head

    monkeypatch.setattr(reader, "revision", revision)
    monkeypatch.setattr(
        reader,
        "files",
        lambda ref: list(artifacts) if ref == build else list(source_files),
    )
    monkeypatch.setattr(
        reader,
        "read",
        lambda ref, path: artifacts[path] if ref == build else sources[path],
    )
    generator = SiteGenerator(reader, "owner/repo")
    current = tmp_path / "current"
    archive = tmp_path / "archive"
    generator.generate(current, archive)
    for lane, folder in (("main", current), ("dev", current / "dev")):
        landing = (folder / "_index.md").read_text()
        assert "history/step0005/" in landing
        assert "history/step0006/" not in landing
        assert "## Development steps" not in landing
        assert not any(line.startswith("# ") for line in landing.splitlines())
        assert not (folder / "steps").exists()
        assert not (folder / "history").exists()
        assert (
            "Qualified current reference."
            in (folder / "reference/index.md").read_text()
        )
        assert "Failed candidate reference." not in "\n".join(
            path.read_text() for path in folder.glob("reference/*.md")
        )
        overview = (archive / lane / "_index.md").read_text()
        assert overview.index("step0006") < overview.index("step0005")
        assert "failed" in overview and "passed" in overview
        assert "Qualified scope" in overview and "Failed scope" in overview
        archived = (archive / lane / "step0005/_index.md").read_text()
        assert "sidebar:\n  exclude: true\n" in archived
        assert "old_case" in archived
        assert (
            "Failed candidate reference."
            in (archive / lane / "step0006/reference/index.md").read_text()
        )
    assert (current / "pr/_index.md").is_file()
    assert not (archive / "pr").exists()

    # A documentation branch can stage one lane independently. Composing
    # these projections reproduces the existing combined presentation input.
    split = tmp_path / "split"
    split_history = tmp_path / "split-history"
    generator.generate_lane("dev", split, split_history)
    assert (split / "dev/_index.md").is_file()
    assert not (split / "_index.md").exists()
    assert not (split / "pr").exists()
    assert not (split_history / "main").exists()
    generator.generate_lane("test", split, split_history)
    assert (split / "pr/_index.md").is_file()
    assert not (split / "_index.md").exists()
    generator.generate_lane("main", split, split_history)

    def files(root: Path) -> dict[str, bytes]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes()
            for path in root.rglob("*")
            if path.is_file()
        }

    assert files(split) == files(current)
    assert files(split_history) == files(archive)


def test_history_lists_parked_step_without_creating_snapshot(tmp_path: Path) -> None:
    generator = SiteGenerator(GitSource(tmp_path), "owner/repo")
    generator._history_lane(
        "dev", tmp_path, ["step0090", "step0092"], None, None, set(), set()
    )
    overview = (tmp_path / "_index.md").read_text()
    assert overview.index("step0092") < overview.index("step0091")
    assert overview.index("step0091") < overview.index("step0090")
    assert "| step0091 | — | Parked (not accepted) |" in overview
    assert "[step0091]" not in overview
    assert not (tmp_path / "step0091").exists()


def test_dhf_project_guides_link_controlled_sources_without_publishing_notes(
    tmp_path: Path,
) -> None:
    def git(*args: str) -> str:
        return subprocess.check_output(
            ["git", "-C", str(tmp_path), *args], text=True
        ).strip()

    git("init", "-b", "dev")
    git("config", "user.name", "Test")
    git("config", "user.email", "test@example.invalid")
    (tmp_path / "step.txt").write_text("step0095\n")
    for path, content in (
        ("docs/dhf/requirements/README.md", "Current requirements."),
        (
            "docs/dhf/architecture/README.md",
            "Current architecture. [Requirements](../requirements/README.md)",
        ),
        ("docs/dhf/risks/design-impact.md", "Controlled risk."),
        ("docs/notes/plan.md", "Private working prose."),
        ("docs/notes/research/draft.md", "Unapproved research."),
    ):
        target = tmp_path / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content)
    git("add", ".")
    git("commit", "-m", "DHF sources")
    head = git("rev-parse", "HEAD")
    git("update-ref", "refs/remotes/origin/dev", head)
    git("update-ref", "refs/remotes/origin/main", head)
    output = tmp_path / "site"
    SiteGenerator(GitSource(tmp_path), "owner/repo").generate(output)
    for lane in (output, output / "dev"):
        page = (lane / "guide/plan/index.md").read_text()
        assert "Private working prose." not in page
        assert "non-normative work record" in page
        assert f"/blob/{head}/docs/notes/plan.md" in page
        architecture = (lane / "guide/architecture/index.md").read_text()
        assert "Current architecture." in architecture
        assert f"/blob/{head}/docs/dhf/requirements/README.md" in architecture
        assert (
            "Current requirements."
            in (lane / "guide/requirements/index.md").read_text()
        )
        assert "Controlled risk." in (lane / "guide/design-impact/index.md").read_text()
        assert "Unapproved research." not in "\n".join(
            item.read_text() for item in lane.glob("guide/*/index.md")
        )
