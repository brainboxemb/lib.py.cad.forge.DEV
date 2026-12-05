"""Baseline evidence stays separate and links only retained files."""

import json

import pytest

from forge_dev_tools.published_evidence import published_baseline, write_baseline

STEP = "step0103"
SHA = "a" * 40
OTHER = "b" * 40
MANIFEST = f"{STEP}/manifest.json"
VERIFICATION = f"{STEP}/tests/verification.json"
REPORT = f"{STEP}/tests/backend.xml"


def _evidence():
    return {
        MANIFEST: {
            "step": STEP,
            "source_sha": SHA,
            "branch": "dev",
            "result": "passed",
            "exploratory": False,
            "native_scope": "primary",
            "gates": dict.fromkeys(
                ("static", "unit", "integration", "docs", "backend"), "passed"
            ),
        },
        VERIFICATION: {
            "schema": 1,
            "step": STEP,
            "source_sha": SHA,
            "source_clean": True,
            "exploratory": False,
            "native_scope": "primary",
            "tests": [
                {
                    "id": "TEST-BOX-NATIVE-GEOMETRY",
                    "source": "tests/test_box.py",
                    "function": "test_box",
                    "line": 9,
                    "cases": [
                        {
                            "nodeid": "tests/test_box.py::test_box",
                            "status": "passed",
                            "report": "tests/backend.xml",
                            "artifacts": [
                                {"path": "examples/missing.json", "sha256": "c" * 64},
                                {"path": "../other/trace.json", "sha256": "d" * 64},
                            ],
                        }
                    ],
                }
            ],
        },
        REPORT: {},
    }


def test_historical_baseline_is_separate_and_retained_paths_only(tmp_path):
    data = _evidence()
    index = write_baseline(tmp_path, set(data), lambda p: json.dumps(data[p]), OTHER)
    assert index["relationship"] == "historical-only"
    assert index["source_sha"] == SHA
    assert index["context_source_sha"] == OTHER
    shard = json.loads((tmp_path / index["logical_prefixes"]["box"]).read_text())
    reference = shard["tests"]["TEST-BOX-NATIVE-GEOMETRY"]
    assert reference["record"] == "evidence/tests/test-box-native-geometry.json"
    record = json.loads((tmp_path / reference["record"]).read_text())
    assert record["source_sha"] == SHA
    case = record["test"]["cases"][0]
    assert case["report"] == REPORT
    assert case["artifacts"] == []
    assert shard["source_sha"] == SHA
    exact, _ = published_baseline(set(data), lambda p: json.dumps(data[p]), SHA)
    assert exact["relationship"] == "exact-source"


@pytest.mark.parametrize(
    ("path", "key", "value"),
    [
        (MANIFEST, "exploratory", True),
        (MANIFEST, "gates", {"unit": "passed"}),
        (MANIFEST, "result", "failed"),
        (VERIFICATION, "source_sha", OTHER),
        (VERIFICATION, "source_clean", False),
        (VERIFICATION, "native_scope", "extended"),
    ],
)
def test_incompatible_evidence_is_unavailable(path, key, value):
    data = _evidence()
    data[path][key] = value
    index, observed = published_baseline(set(data), lambda p: json.dumps(data[p]), SHA)
    assert index["status"] == "unavailable"
    assert observed == {}


@pytest.mark.parametrize(
    ("observed", "retained", "native", "linked"),
    [
        ({"cli_version": "0.54.1"}, {"cli_version": "0.54.1"}, True, True),
        ({"cli_version": "0.54.1"}, {"cli_version": "0.54.1"}, False, False),
        ({"cli_version": "0.54.1"}, {"cli_version": "0.53.0"}, True, False),
        ({"cli_version": "0.54.1"}, None, True, False),
        ({}, {}, True, False),
        (None, {"cli_version": "0.54.1"}, True, False),
    ],
)
def test_native_runtime_links_only_matching_retained_record(
    tmp_path, observed, retained, native, linked
):
    data = _evidence()
    runtime = f"{STEP}/runtime.json"
    data[VERIFICATION]["runtime"] = observed
    data[VERIFICATION]["tests"][0]["cases"][0]["native"] = native
    if retained is not None:
        data[runtime] = retained
    index = write_baseline(tmp_path, set(data), lambda p: json.dumps(data[p]), OTHER)
    record = json.loads(
        (tmp_path / "evidence/tests/test-box-native-geometry.json").read_text()
    )
    assert record.get("native_runtime") == (runtime if linked else None)
    assert index.get("native_runtime") == (
        runtime if observed and observed == retained else None
    )
    assert record["source_sha"] == SHA
    assert index["relationship"] == "historical-only"


def test_unreadable_runtime_does_not_invalidate_baseline(tmp_path):
    data = _evidence()
    runtime = f"{STEP}/runtime.json"
    data[VERIFICATION]["runtime"] = {"cli_version": "0.54.1"}
    data[VERIFICATION]["tests"][0]["cases"][0]["native"] = True
    data[runtime] = None
    index = write_baseline(
        tmp_path,
        set(data),
        lambda p: "{" if p == runtime else json.dumps(data[p]),
        OTHER,
    )
    assert index["status"] == "available"
    assert "native_runtime" not in index
    record = json.loads(
        (tmp_path / "evidence/tests/test-box-native-geometry.json").read_text()
    )
    assert "native_runtime" not in record
