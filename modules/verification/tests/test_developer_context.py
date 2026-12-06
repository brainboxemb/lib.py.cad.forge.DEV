"""Verify developer-context discovery without importing Forge or executing CAD."""

import json
from pathlib import Path
from time import perf_counter

import pytest
import yaml

from forge_dev_tools.developer_context import (
    _evidence,
    checkout_identity,
    context_from_inventory,
    load_context_inventory,
    project_context,
    render_context,
    select_context,
    source_context,
)

ROOT = Path(__file__).resolve().parents[3]


@pytest.fixture(scope="module")
def context_query():
    """Reuse the exact source inventory for independent projection assertions."""
    identity = checkout_identity(ROOT)
    inventory = load_context_inventory(ROOT)
    assert checkout_identity(ROOT) == identity

    def query(identifier, *, scope="family"):
        return context_from_inventory(
            ROOT, identifier, inventory, identity, scope=scope
        )

    yield query
    assert checkout_identity(ROOT) == identity


@pytest.mark.parametrize(
    ("query", "family", "counts", "implementation"),
    [
        (
            "primitives3d.box",
            "primitives3d/box",
            (3, 1, 4, 4),
            "src/cbpf/frontend/primitives3d/box.py",
        ),
        (
            "features.shell",
            "features/shell",
            (6, 3, 13, 13),
            "src/cbpf/frontend/primitives3d/shape.py",
        ),
        (
            "components.at-occurrence",
            "transformations/occurrence-placement",
            (4, 4, 10, 10),
            "src/cbpf/frontend/components/component.py",
        ),
    ],
)
def test_current_checkout_pilot(
    query: str,
    family: str,
    counts: tuple[int, ...],
    implementation: str,
    capsys,
    context_query,
) -> None:
    """Compare exact S100 reviewed baseline against real source discovery."""
    started = perf_counter()
    context = context_query(query)
    elapsed = perf_counter() - started
    if query == "primitives3d.box":
        assert source_context(ROOT, query) == context
    assert family in {row["key"] for row in context["families"]}
    assert implementation in {
        item.get("source") for row in context["api"] for item in row["implementation"]
    }
    # The counts are an S100 pilot baseline, not a perpetual product constraint.
    actual = tuple(
        len(context[key])
        for key in ("specifications", "backends", "verifications", "tests")
    )
    if context["revision"]["step"] == "step0100":
        assert actual == counts
    assert context["evidence"]["state"] == "unavailable"
    for row in context["api"]:
        assert (ROOT / row["source"]).is_file()
    for key in ("families", "specifications", "backends", "verifications", "tests"):
        for row in context[key]:
            assert (ROOT / row["source"]).is_file()
    md, js, compact, ym = (
        render_context(context, fmt) for fmt in ("md", "json", "json-compact", "yaml")
    )
    assert json.loads(js) == json.loads(compact) == yaml.safe_load(ym) == context
    index = project_context(context, "index")
    grouped = render_context(context, "md-grouped")
    index_md = render_context(index, "md")
    index_grouped = render_context(index, "md-grouped")
    index_json = render_context(index, "json-compact")
    for key in ("specifications", "backends", "verifications", "tests"):
        assert [row["id"] for row in index[key]] == [row["id"] for row in context[key]]
        for row in context[key]:
            assert row["id"] in md and row["source"] in md
            assert row["id"] in index_md and row["source"] in index_md
            assert row["id"] in grouped and row["source"] in grouped
            assert row["id"] in index_grouped and row["source"] in index_grouped
            if key != "tests":
                line = (ROOT / row["source"]).read_text(encoding="utf-8").splitlines()
                assert row["id"] in line[row["line"] - 1]
    assert len(index_md) < len(md)
    assert len(index_grouped) < len(index_md)
    assert len(grouped) < len(md)
    with capsys.disabled():
        print(
            f"Context pilot {query}: {actual}, context projection {elapsed:.3f}s, "
            f"MD={len(md.encode())} JSON={len(js.encode())} "
            f"compact JSON={len(compact.encode())} YAML={len(ym.encode())} bytes; "
            f"grouped MD={len(grouped.encode())}; "
            f"index MD={len(index_md.encode())} "
            f"index grouped MD={len(index_grouped.encode())} "
            f"index compact JSON={len(index_json.encode())} bytes"
        )
        if query == "primitives3d.box":
            print("Example grouped index for review:\n" + index_grouped)


def test_reverse_test_and_contract_navigation(context_query) -> None:
    query = "TEST-BOX-NATIVE-GEOMETRY"
    context = context_query(query)
    assert query in context["seeds"]
    assert "VER-BOX-NATIVE-GEOMETRY" in context["seeds"]
    assert any(row["id"] == "SPEC-BOX-GEOMETRY" for row in context["specifications"])
    assert any(row["id"] == "primitives3d.box" for row in context["api"])
    assert context["evidence"]["state"] == "unavailable"
    assert context["requirements"]
    assert context["reading"]


def test_unmapped_operation_and_unknown_target_are_not_no_impact(
    context_query,
) -> None:
    context = context_query("cadmath.abs")
    assert context["api"]
    assert context["families"] == []
    assert any("impact remains unknown" in item for item in context["warnings"])
    with pytest.raises(ValueError, match="impact is unknown"):
        source_context(ROOT, "not-a-known-operation")


def test_direct_scope_keeps_explicit_change_and_debug_relationships(
    capsys, context_query
) -> None:
    query = "SPEC-BOX-DIMENSIONS"
    full = context_query(query)
    focused = context_query(query, scope="direct")
    assert [row["id"] for row in focused["specifications"]] == [query]
    assert not focused["backends"]
    assert {row["id"] for row in focused["verifications"]} == {
        "VER-BOX-API-DIMENSIONS",
        "VER-BOX-API-INTENT",
        "VER-BOX-SYMBOLIC-DIMENSIONS",
    }
    assert {row["id"] for row in focused["tests"]} == {
        "TEST-BOX-API-DIMENSIONS",
        "TEST-BOX-API-INTENT",
    }
    assert [row["id"] for row in focused["api"]] == ["primitives3d.box"]
    assert any("omits broader" in warning for warning in focused["warnings"])
    a = render_context(full, "md-grouped")
    b = render_context(focused, "md-grouped")
    assert len(b) < len(a)
    case = context_query("TEST-BOX-NATIVE-GEOMETRY", scope="direct")
    assert [row["id"] for row in case["tests"]] == ["TEST-BOX-NATIVE-GEOMETRY"]
    assert [row["id"] for row in case["verifications"]] == ["VER-BOX-NATIVE-GEOMETRY"]
    assert {row["id"] for row in case["specifications"]} == {
        "SPEC-BOX-GEOMETRY",
        "SPEC-BOX-AXES",
        "SPEC-BOX-ORIGIN",
        "SPEC-BOX-UNITS",
    }
    with capsys.disabled():
        print(
            f"Direct scope {query}: family={len(a.encode())}, direct={len(b.encode())} bytes"
        )


def test_source_and_parameterized_case_queries(context_query) -> None:
    source = "api/modeling/primitives3d/box.yml"
    context = context_query(source)
    assert context["seeds"] == ["primitives3d.box"]
    assert context_query("src/cbpf/frontend/primitives3d/box.py")["api"]
    node = (
        "tests/integration/backend/solidcraft/test_adapter_shell.py"
        "::test_adapter_shell_saved_edits[rect]"
    )
    from_case = context_query(node)
    assert "TEST-SC-SHELL-NATIVE-WALL-EDIT" in from_case["seeds"]
    assert from_case["evidence"]["state"] == "unavailable"
    unmapped = context_query("src/cbpf/ir/__init__.py")
    assert unmapped["unmapped_source"] == "src/cbpf/ir/__init__.py"
    assert unmapped["seeds"] == []
    assert any("unknown" in warning for warning in unmapped["warnings"])


def test_unmarked_native_diagnostic_has_source_without_invented_contract(
    context_query,
) -> None:
    node = (
        "tests/integration/forge/test_component_instances_native.py"
        "::test_path_cut_and_linked_placement_parameter_telemetry"
    )
    context = context_query(node)
    assert context["unmapped_test"]["test"] == node.split("::")[-1]
    assert context["unmapped_test"]["line"] > 0
    assert "Given:" in context["unmapped_test"]["contract"]
    assert context["tests"] == context["verifications"] == []
    assert any("Unmarked test" in warning for warning in context["warnings"])
    assert context["evidence"]["state"] == "unavailable"


def test_markdown_links_use_exact_clean_revision() -> None:
    context = {
        "query": "box",
        "revision": {
            "repository_url": "https://github.com/example/repo",
            "source_sha": "a" * 40,
            "dirty": False,
        },
        "api": [{"id": "box", "source": "api/box.yml", "line": 7}],
    }
    md = render_context(context, "md", links=True)
    assert "/blob/" + "a" * 40 + "/api/box.yml#L7" in md
    grouped = render_context(context, "md-grouped", links=True)
    assert "/blob/" + "a" * 40 + "/api/box.yml#L7" in grouped
    assert "/blob/" not in render_context(context, "md")
    context["revision"]["dirty"] = True
    assert "/blob/" not in render_context(context, "md", links=True)


def test_shared_verification_does_not_expand_transitively() -> None:
    api = [
        {"id": "a", "implementation": []},
        {"id": "b", "implementation": []},
    ]
    specs = {
        "families": [
            {
                "key": "family-a",
                "title": "A",
                "source": "a.yml",
                "api": ["a"],
                "specifications": [{"id": "SPEC-A"}],
            },
            {
                "key": "family-b",
                "title": "B",
                "source": "b.yml",
                "api": ["b"],
                "specifications": [{"id": "SPEC-B"}],
            },
        ],
        "backends": [],
        "verifications": [{"id": "VER-SHARED", "verifies": ["SPEC-A", "SPEC-B"]}],
    }
    tests = [
        {
            "id": "TEST-SHARED",
            "source": "tests/test_shared.py",
            "function": "test_shared",
            "verifies": ["VER-SHARED"],
        }
    ]
    from_a = select_context("a", api, specs, tests)
    assert [row["key"] for row in from_a["families"]] == ["family-a"]
    assert from_a["tests"] == tests
    from_test = select_context("TEST-SHARED", api, specs, tests)
    assert [row["key"] for row in from_test["families"]] == ["family-a", "family-b"]


def test_only_exact_clean_evidence_is_joined(tmp_path: Path) -> None:
    sha = "a" * 40
    revision = {"step": "step0100", "source_sha": sha, "dirty": False}
    test = {
        "id": "TEST-BOX",
        "source": "tests/test_box.py",
        "function": "test_box",
        "line": 7,
        "verifies": ["VER-BOX"],
    }
    manifest = {
        "step": "step0100",
        "source_sha": sha,
        "exploratory": False,
        "result": "failed",
    }
    report = {
        "schema": 1,
        "step": "step0100",
        "source_sha": sha,
        "source_clean": True,
        "exploratory": False,
        "native_scope": "primary",
        "runtime": {"cli_version": "solidcraft-cli 0.54.1"},
        "tests": [
            {
                **test,
                "cases": [
                    {
                        "nodeid": "tests/test_box.py::test_box",
                        "status": "failed",
                        "report": "tests/unit.xml",
                        "native": False,
                    }
                ],
            }
        ],
    }
    (tmp_path / "tests").mkdir()
    (tmp_path / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    path = tmp_path / "tests/verification.json"
    path.write_text(json.dumps(report), encoding="utf-8")
    observed = _evidence(tmp_path, revision, [test])
    assert observed["state"] == "observed"
    assert observed["result"] == "failed"
    assert observed["tests"][0]["cases"][0]["status"] == "failed"
    assert _evidence(tmp_path, {**revision, "dirty": True}, [test])["state"] == "stale"
    stale = _evidence(tmp_path, {**revision, "source_sha": "b" * 40}, [test])
    assert stale["state"] == "stale" and "tests" not in stale
    report["exploratory"] = True
    path.write_text(json.dumps(report), encoding="utf-8")
    assert _evidence(tmp_path, revision, [test])["state"] == "diagnostic"
    report["tests"][0]["line"] = 8
    path.write_text(json.dumps(report), encoding="utf-8")
    with pytest.raises(ValueError, match="declaration differs"):
        _evidence(tmp_path, revision, [test])
