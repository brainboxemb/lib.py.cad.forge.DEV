"""Semantic declarations and real pytest/JUnit identity evidence."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from forge_dev_tools.modeling_api import load_contract, specification_api_ids
from forge_dev_tools.pages.generator import _verification_cases
from forge_dev_tools.specifications import load_specifications
from forge_dev_tools.verification_links import collect_results, declarations

ROOT = Path(__file__).resolve().parents[2]
SHA = "a" * 40
VER = "VER-BOX"
MARK = '@pytest.mark.verifies("VER-BOX", id="TEST-BOX")'


def test_active_box_declarations_match_independent_verifications() -> None:
    specs = load_specifications(ROOT, specification_api_ids(ROOT, load_contract(ROOT)))
    assert specs is not None
    ids = {item["id"] for item in specs["verifications"]}
    tests = declarations(ROOT, ids)
    by_id = {row["id"]: row["verifies"] for row in tests}
    expected = {
        "TEST-BOX-API-INTENT": ["VER-BOX-API-INTENT"],
        "TEST-BOX-NATIVE-GEOMETRY": ["VER-BOX-NATIVE-GEOMETRY"],
        "TEST-BOX-API-DIMENSIONS": ["VER-BOX-API-DIMENSIONS"],
        "TEST-SC-BOX-ANCHOR-EDIT": ["VER-SC-BOX-ANCHOR-EDIT"],
    }
    assert all(by_id.get(identifier) == refs for identifier, refs in expected.items())
    assert by_id["TEST-HOLE-COPY-IDENTITY"] == ["VER-HOLE-COPY-IDENTITY"]
    assert by_id["TEST-SHELL-NATIVE-FACE-ATTACHMENT"] == [
        "VER-SHELL-NATIVE-FACE-SELECT",
        "VER-SHELL-NATIVE-ATTACHED-CUTS",
    ]
    assert by_id["TEST-HOLE-UNSUPPORTED-PATTERN"] == ["VER-HOLE-UNSUPPORTED-PATTERN"]


def test_logical_identity_survives_file_and_function_rename(tmp_path: Path) -> None:
    path = _source(tmp_path, MARK + "\ndef test_old(): pass\n")
    old = declarations(tmp_path, {VER})[0]
    new_path = path.with_name("test_new.py")
    path.rename(new_path)
    new_path.write_text(MARK + "\ndef test_new(): pass\n", encoding="utf-8")
    new = declarations(tmp_path, {VER})[0]
    assert old["id"] == new["id"]
    assert old["source"] != new["source"]
    assert old["function"] != new["function"]


@pytest.mark.parametrize(
    ("code", "message"),
    [
        (
            MARK + "\ndef test_a(): pass\n" + MARK + "\ndef test_b(): pass\n",
            "Duplicate",
        ),
        (MARK.replace("VER-BOX", "VER-MISSING") + "\ndef test_a(): pass", "Unknown"),
        (MARK.replace("TEST-BOX", "box") + "\ndef test_a(): pass", "Invalid"),
        ("@pytest.mark.verifies\ndef test_a(): pass", "module-level"),
    ],
)
def test_invalid_declarations(tmp_path: Path, code: str, message: str) -> None:
    _source(tmp_path, code)
    with pytest.raises(ValueError, match=message):
        declarations(tmp_path, {VER})


def test_real_pytest_sidecar_matches_pass_fail_skip_and_parameter_ids(
    tmp_path: Path,
) -> None:
    _source(
        tmp_path,
        "import pytest\n"
        + MARK
        + '\n@pytest.mark.parametrize("value", [1, 2, 3], ids=["a", "b::c", "skip"])\n'
        + "def test_case(value):\n"
        + '    if value == 3: pytest.skip("not supported")\n'
        + "    assert value == 1\n",
    )
    (tmp_path / "pyproject.toml").write_text(
        '[tool.pytest.ini_options]\nmarkers = ["verifies: verification"]\n',
        encoding="utf-8",
    )
    (tmp_path / "docs/specifications").mkdir(parents=True)
    (tmp_path / "step.txt").write_text("step0087\n", encoding="utf-8")
    output = tmp_path / "out"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "forge_dev_tools.verification_collection",
            "tests",
            "-q",
            f"--junitxml={output / 'tests/unit.xml'}",
        ],
        cwd=tmp_path,
        env={
            **os.environ,
            "FORGE_STEP": str(tmp_path),
            "FORGE_VERIFICATION_SOURCE": SHA,
        },
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 1, result.stdout + result.stderr
    tests = declarations(tmp_path, {VER})
    report = _report(tmp_path, output, tests)
    assert {case["nodeid"]: case["status"] for case in report["tests"][0]["cases"]} == {
        "tests/test_case.py::test_case[a]": "passed",
        "tests/test_case.py::test_case[b::c]": "failed",
        "tests/test_case.py::test_case[skip]": "skipped",
    }
    text = "\n".join(_verification_cases(VER, report))
    assert "TEST-BOX" in text and "failed" in text and "skipped" in text
    assert "TEST-BOX" not in "\n".join(_verification_cases("VER-OTHER", report))


@pytest.mark.parametrize("layer", ["unit", "backend"])
def test_real_pytest_collection_uses_dhf_authority(tmp_path: Path, layer: str) -> None:
    """Retain exact marked evidence after relocating the formal sources."""
    _source(tmp_path, "import pytest\n" + MARK + "\ndef test_case(): pass\n")
    (tmp_path / "pyproject.toml").write_text(
        '[tool.pytest.ini_options]\nmarkers = ["verifies: verification"]\n',
        encoding="utf-8",
    )
    (tmp_path / "docs/dhf/specifications").mkdir(parents=True)
    (tmp_path / "step.txt").write_text("step0095\n", encoding="utf-8")
    output = tmp_path / "out"
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "-p",
            "forge_dev_tools.verification_collection",
            "tests",
            "-q",
            f"--junitxml={output / f'tests/{layer}.xml'}",
        ],
        cwd=tmp_path,
        env={
            **os.environ,
            "FORGE_STEP": str(tmp_path),
            "FORGE_VERIFICATION_SOURCE": SHA,
            "FORGE_NATIVE_SCOPE": "primary",
        },
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr
    nodeid = "tests/test_case.py::test_case"
    if layer == "backend":
        (output / "tests/model-selection.json").write_text(
            json.dumps(
                {"native_scope": "primary", "selected": [nodeid], "omitted": []}
            ),
            encoding="utf-8",
        )
    tests = declarations(tmp_path, {VER})
    cases = _report(tmp_path, output, tests)["tests"][0]["cases"]
    assert len(cases) == 1
    assert cases[0]["nodeid"] == nodeid
    assert cases[0]["report"] == f"tests/{layer}.xml"
    assert cases[0]["native"] is (layer == "backend")
    assert cases[0]["status"] == (
        "runtime_unverified" if layer == "backend" else "passed"
    )


def test_stale_and_duplicate_evidence_rejected(tmp_path: Path) -> None:
    _source(tmp_path, MARK + "\ndef test_case(): pass")
    tests = declarations(tmp_path, {VER})
    output = tmp_path / "out"
    sidecar = _sidecar(output, "unit", SHA, tests[0])
    data = json.loads(sidecar.read_text())
    data["source_sha"] = "b" * 40
    sidecar.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="Stale"):
        _report(tmp_path, output, tests)
    data["source_sha"] = SHA
    data["nodes"] *= 2
    sidecar.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="Duplicate"):
        _report(tmp_path, output, tests)
    data["nodes"] = data["nodes"][:1]
    sidecar.write_text(json.dumps(data))
    xml = sidecar.with_name("unit.xml")
    case = '<testcase classname="tests.test_case" name="test_case"/>'
    xml.write_text("<testsuite>" + case * 2 + "</testsuite>")
    with pytest.raises(ValueError, match="Ambiguous JUnit"):
        _report(tmp_path, output, tests)


def test_native_result_needs_runtime_and_omissions_are_explicit(tmp_path: Path) -> None:
    _source(tmp_path, MARK + "\ndef test_case(): pass")
    tests = declarations(tmp_path, {VER})
    output = tmp_path / "out"
    sidecar = _sidecar(output, "backend", SHA, tests[0])
    sidecar.with_name("backend.xml").write_text(
        '<testsuite><testcase classname="tests.test_case" name="test_case"/></testsuite>'
    )
    selection = output / "tests/model-selection.json"
    selection.write_text(
        json.dumps(
            {
                "native_scope": "primary",
                "omitted": ["tests/test_case.py::test_case[other]"],
            }
        )
    )
    report = _report(tmp_path, output, tests)
    assert [case["status"] for case in report["tests"][0]["cases"]] == [
        "runtime_unverified",
        "omitted",
    ]
    (tmp_path / "runtime.yml").write_text(
        'image: example:v1\nsolidcraft_version: "1.0"\n'
    )
    runtime = {
        "image": "example:v1",
        "cli_version": "solidcraft-cli 1.0",
        "image_id": "sha256:example",
        "repo_digests": ["example@sha256:example"],
    }
    (output / "runtime.json").write_text(json.dumps(runtime))
    report = _report(tmp_path, output, tests)
    assert report["tests"][0]["cases"][0]["status"] == "passed"
    assert report["runtime"] == runtime


def test_collected_without_junit_is_not_a_pass(tmp_path: Path) -> None:
    _source(tmp_path, MARK + "\ndef test_case(): pass")
    tests = declarations(tmp_path, {VER})
    output = tmp_path / "out"
    assert _report(tmp_path, output, tests)["tests"][0]["cases"] == []
    _sidecar(output, "unit", SHA, tests[0])
    assert (
        _report(tmp_path, output, tests)["tests"][0]["cases"][0]["status"] == "not_run"
    )


def test_missing_selected_native_collection_cannot_look_verified(
    tmp_path: Path,
) -> None:
    _source(tmp_path, MARK + "\ndef test_case(): pass")
    tests = declarations(tmp_path, {VER})
    output = tmp_path / "out"
    folder = output / "tests"
    folder.mkdir(parents=True)
    (folder / "backend.xml").write_text("<testsuite/>", encoding="utf-8")
    (folder / "model-selection.json").write_text(
        json.dumps(
            {
                "native_scope": "primary",
                "selected": ["tests/test_case.py::test_case"],
                "omitted": [],
            }
        ),
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="lack collection evidence"):
        _report(tmp_path, output, tests)


def test_native_worker_sidecars_keep_cases_and_runtime_separate(tmp_path: Path) -> None:
    _source(tmp_path, MARK + "\ndef test_case(): pass")
    tests = declarations(tmp_path, {VER})
    output = tmp_path / "out"
    (output / "tests").mkdir(parents=True)
    (tmp_path / "runtime.yml").write_text(
        'image: example:v1\nsolidcraft_version: "1.0"\n', encoding="utf-8"
    )
    runtime = {
        "image": "example:v1",
        "cli_version": "solidcraft-cli 1.0",
        "image_id": "sha256:example",
        "repo_digests": ["example@sha256:example"],
    }
    (output / "runtime.json").write_text(json.dumps(runtime), encoding="utf-8")
    nodes = []
    for index in (1, 2):
        worker = output / "native-workers" / f"worker-{index}"
        sidecar = _sidecar(worker, "backend", SHA, tests[0])
        data = json.loads(sidecar.read_text())
        data["step"] = tmp_path.name
        data["nodes"][0]["nodeid"] += f"[{index}]"
        nodes.append(data["nodes"][0]["nodeid"])
        sidecar.write_text(json.dumps(data), encoding="utf-8")
        (worker / "runtime.json").write_text(json.dumps(runtime), encoding="utf-8")
        sidecar.with_name("backend.xml").write_text(
            f'<testsuite><testcase classname="tests.test_case" name="test_case[{index}]"/>'
            "</testsuite>",
            encoding="utf-8",
        )
    (output / "tests/model-selection.json").write_text(
        json.dumps({"native_scope": "primary", "selected": nodes, "omitted": []}),
        encoding="utf-8",
    )
    report = _report(tmp_path, output, tests)
    assert [case["nodeid"] for case in report["tests"][0]["cases"]] == nodes
    assert {case["status"] for case in report["tests"][0]["cases"]} == {"passed"}
    (output / "native-workers/worker-2/runtime.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="worker runtime mismatch"):
        _report(tmp_path, output, tests)


def _source(root: Path, code: str) -> Path:
    path = root / "tests/test_case.py"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(code, encoding="utf-8")
    return path


def _sidecar(output: Path, layer: str, source: str, row: dict) -> Path:
    path = output / f"tests/{layer}.verification-collection.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    data = {
        "schema": 1,
        "step": output.parent.name,
        "source_sha": source,
        "native_scope": "primary",
        "nodes": [
            {
                "nodeid": f"{row['source']}::{row['function']}",
                "id": row["id"],
                "verifies": row["verifies"],
            }
        ],
    }
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def _report(root: Path, output: Path, tests: list[dict]) -> dict:
    return collect_results(
        root,
        output,
        tests,
        source_sha=SHA,
        exploratory=True,
        source_clean=True,
        native_scope="primary",
    )
