"""Public configuration collaboration with native saved history."""

import json
import math
from dataclasses import asdict

import pytest


@pytest.mark.verifies(
    "VER-CONFIG-PUBLIC-ROWS-DRIVE",
    id="TEST-CONFIG-PUBLIC-ROWS-DRIVE",
)
def test_public_configuration_saved_rows_and_drive(
    native_case, forge_session, native_session, native_query
):
    """Given: One final body with a named through cut and an independent drive.
    When: Build once, reopen, switch row and enable or disable the checkbox.
    Then: Native geometry and persisted configuration match analytic values.
    """
    output, command = native_case("public_configuration")
    source = """
from forge import BOTTOM, Box, Cylinder, Parameter, feature
size_mm = Parameter("size_mm", 80)
installed = Parameter("installed", 0, unit="")
body = Box(size_mm, 20, 4 + installed * 2, anchor=BOTTOM, name="Plate")
cutter = Cylinder(d=5, h=20)
with feature("panel_pin") as pin:
    body = body - cutter
body.configure(active="Medium", columns=(size_mm, installed, pin),
    rows={"Small": (60, 0, True), "Medium": (80, 0, True),
          "Large": (100, 0, False)}, drives={"Installed": (installed, 1)})
"""
    with forge_session(output, command) as (forge, backend):
        model = forge.load_model(source, filename="public_configuration.py")
        result = forge.execute(model)
        assert result.created_bodies == ("Plate",)
        _measure(backend, 80, 0, True)
        forge.save(output / "model.sc")
    with native_session(output, command, "reopen-session.json") as backend:
        query = native_query
        query(backend, "doc.open", {"path": str(output / "model.sc")})
        table = query(backend, "config.table", {})
        assert table["active"] == "Medium" and table["matches"]
        (rule,) = table["rules"]
        assert rule["name"] == "Installed" and not rule["enabled"]
        for row, size, installed, suppressed in (
            ("Small", 60, 0, True),
            ("Large", 100, 0, False),
            ("Large", 100, 1, False),
            ("Small", 60, 1, True),
            ("Medium", 80, 0, True),
        ):
            query(
                backend, "config.rule", {"rule": {**rule, "enabled": bool(installed)}}
            )
            result = query(backend, "config.activate", {"row": row})
            assert result["errors"] == [] and result["matches"]
            _measure(backend, size, installed, suppressed)
        backend.save(output / "restored.sc")


def _measure(backend, size, installed, suppressed):
    (body,) = backend.measure()
    height = 4 + installed * 2
    assert body.closed and body.name == "Plate"
    assert body.minimum == pytest.approx((-size / 2, -10, 0))
    assert body.maximum == pytest.approx((size / 2, 10, height))
    area = size * 20 - (0 if suppressed else math.pi * 2.5**2)
    assert body.volume_mm3 == pytest.approx(area * height, abs=1e-5, rel=0)


@pytest.mark.verifies(
    "VER-CONFIG-PUBLIC-INITIAL-SUPPRESSION",
    id="TEST-CONFIG-PUBLIC-INITIAL-SUPPRESSION",
)
def test_public_initial_suppression_of_native_hole(
    native_case, forge_session, native_session, native_query
):
    """Given: A face-relative native Hole with an initially suppressed feature.
    When: Build once, save/reopen, restore the hole and suppress it again.
    Then: The native history persists and the exact through-hole volume returns.
    """
    output, command = native_case("public_initial_suppression")
    source = """
from forge import BOTTOM, Box, Hole, feature
body = Box(80, 20, 4, anchor=BOTTOM, name="Plate")
with feature("panel_pin", suppressed=True):
    body = body + Hole(d=5, through_all=True).on(body.top)
"""
    with forge_session(output, command) as (forge, backend):
        model = forge.load_model(source, filename="public_initial_suppression.py")
        result = forge.execute(model)
        _measure(backend, 80, 0, True)
        (identity,) = result.created_features
        forge.save(output / "model.sc")
    with native_session(output, command, "reopen-session.json") as backend:
        query = native_query
        query(backend, "doc.open", {"path": str(output / "model.sc")})
        _measure(backend, 80, 0, True)
        for suppressed in (False, True):
            response = query(
                backend,
                "timeline.suppress",
                {"feature": identity, "suppressed": suppressed},
            )
            assert response["feature"] == identity
            assert response["suppressed"] is suppressed
            assert not response.get("failing")
            _measure(backend, 80, 0, suppressed)
        backend.save(output / "restored.sc")


@pytest.mark.verifies(
    "VER-CONFIG-PUBLIC-INDEPENDENT-CHILD",
    id="TEST-CONFIG-PUBLIC-INDEPENDENT-CHILD",
)
def test_component_configuration_targets_independent_child_definition(
    native_case, forge_session, native_session, native_query
):
    """Given: Two independent child definitions with the same authored cut name.
    When: Configure one child's cut through the completed parent.
    Then: Only that child's history changes, including after save/reopen.
    """
    output, command = native_case("component_configuration")
    source = """
from forge import BOTTOM, Box, Component, Cylinder, Parameter, feature
size_mm = Parameter("size_mm", 80)
with Component("Assembly") as model:
    with Component("Left") as left:
        body = Box(size_mm, 20, 4, anchor=BOTTOM, name="LeftPlate")
        cutter = Cylinder(d=5, h=20)
        with feature("panel_pin", suppressed=True):
            body = body - cutter
    left.at(x=-100)
    with Component("Right") as right:
        body = Box(size_mm, 20, 4, anchor=BOTTOM, name="RightPlate")
        cutter = Cylinder(d=5, h=20)
        with feature("panel_pin", suppressed=True):
            body = body - cutter
    right.at(x=100)
model.configure(active="Medium", columns=(size_mm, model.child("Right").feature("panel_pin")),
    rows={"Small": (60, True), "Medium": (80, True), "Large": (100, False)})
"""
    with forge_session(output, command) as (forge, backend):
        model = forge.load_model(source, filename="component_configuration.py")
        forge.execute(model)
        _measure_children(backend, 80, True)
        forge.save(output / "model.sc")
    with native_session(output, command, "reopen-session.json") as backend:
        query = native_query
        query(backend, "doc.open", {"path": str(output / "model.sc")})
        for row, size, suppressed in (
            ("Small", 60, True),
            ("Large", 100, False),
            ("Medium", 80, True),
        ):
            result = query(backend, "config.activate", {"row": row})
            assert result["errors"] == [] and result["matches"]
            _measure_children(backend, size, suppressed)
        backend.save(output / "restored.sc")


def _measure_children(backend, size, suppressed):
    bodies = {body.name: body for body in backend.measure()}
    assert set(bodies) == {"LeftPlate", "RightPlate"}
    for name, x in (("LeftPlate", -100), ("RightPlate", 100)):
        body = bodies[name]
        assert body.closed
        assert body.minimum == pytest.approx((x - size / 2, -10, 0))
        assert body.maximum == pytest.approx((x + size / 2, 10, 4))
        cut_area = math.pi * 2.5**2 if name == "RightPlate" and not suppressed else 0
        assert body.volume_mm3 == pytest.approx((size * 20 - cut_area) * 4)


@pytest.mark.verifies(
    "VER-CONFIG-PUBLIC-BINARY-CLAMP",
    id="TEST-CONFIG-PUBLIC-BINARY-CLAMP",
)
def test_public_free_installed_clamp_ring(
    native_case, forge_session, native_session, native_query
):
    """Given: The exact Free/Installed endpoints of the production four-arc ring.
    When: Configure the unitless binary drive and change it in the saved document.
    Then: Both supported states match independent analytic radius and opening geometry.
    """
    output, command = native_case("public_installed_clamp")
    source = """
from math import cos, radians, sin
from forge import ArcTo, Close, Parameter, Path2D, Start

installed = Parameter("installed", 0, unit="")
bore_mm = Parameter("bore_mm", 9.6 + installed * 0.4)
opening_deg = Parameter("opening_deg", 90 + installed * 9)
opening_ratio = Parameter("opening_ratio", (opening_deg - 90) / 9, unit="")
# Exact direction vectors at the two binary states; not a general trig API.
C_FREE = cos(radians(45))
C_INSTALLED = cos(radians(49.5))
S_FREE = sin(radians(45))
S_INSTALLED = sin(radians(49.5))
c = C_FREE + opening_ratio * (C_INSTALLED - C_FREE)
s = S_FREE + opening_ratio * (S_INSTALLED - S_FREE)
LIP_RADIUS_MM = 1
inner = bore_mm / 2
outer = inner + 2
mid = inner + 1
outer_x = outer * c
outer_y = outer * s
inner_x = inner * c
inner_y = inner * s
lip_x = mid * c
lip_y = mid * s
path = Path2D([
    Start(outer_x, outer_y),
    ArcTo(through=(-outer, 0), end=(outer_x, -outer_y)),
    ArcTo(through=(lip_x + LIP_RADIUS_MM * s, -lip_y + LIP_RADIUS_MM * c),
          end=(inner_x, -inner_y)),
    ArcTo(through=(-inner, 0), end=(inner_x, inner_y)),
    ArcTo(through=(lip_x + LIP_RADIUS_MM * s, lip_y - LIP_RADIUS_MM * c),
          end=(outer_x, outer_y)),
    Close(),
])
model = path.extrude(12, name="Clamp")
model.configure(active="Normal", columns=(installed,), rows={"Normal": (0,)},
    drives={"Installed": (installed, 1)})
"""
    with forge_session(output, command) as (forge, backend):
        model = forge.load_model(source, filename="public_installed_clamp.py")
        result = forge.execute(model)
        assert result.created_bodies == ("Clamp",)
        (sketch,) = result.created_sketches
        _verify_ring(backend, native_query, sketch, 0)
        forge.save(output / "model.sc")
    with native_session(output, command, "reopen-session.json") as backend:
        query = native_query
        query(backend, "doc.open", {"path": str(output / "model.sc")})
        table = query(backend, "config.table", {})
        (rule,) = table["rules"]
        assert not rule["enabled"]
        for enabled in (True, False, True, False):
            query(backend, "config.rule", {"rule": {**rule, "enabled": enabled}})
            result = query(backend, "config.activate", {"row": "Normal"})
            assert result["errors"] == [] and result["matches"]
            _verify_ring(backend, query, sketch, int(enabled))
        backend.save(output / "restored.sc")


def _verify_ring(backend, query, sketch, installed):
    (body,) = backend.measure()
    inner = (9.6 + installed * 0.4) / 2
    outer = inner + 2
    opening = math.radians(90 + installed * 9)
    area = (2 * math.pi - opening) * (outer**2 - inner**2) / 2 + math.pi
    assert body.closed and body.name == "Clamp"
    assert body.volume_mm3 == pytest.approx(area * 12, abs=1e-4, rel=0)
    assert body.minimum == pytest.approx((-outer, -outer, 0), abs=1e-5)
    assert body.maximum == pytest.approx(
        ((inner + 1) * math.cos(opening / 2) + 1, outer, 12), abs=1e-5
    )
    inspected = query(backend, "sketch.inspect", {"sketch": sketch})
    arcs = [
        curve["radius"]
        for curve in inspected["curves"]
        if curve["type"] == "arc" and not curve.get("construction")
    ]
    assert sorted(arcs) == pytest.approx([1, 1, inner, outer], abs=1e-5)


@pytest.mark.verifies(
    "VER-CONFIG-PUBLIC-LINKED-DEFINITION",
    id="TEST-CONFIG-PUBLIC-LINKED-DEFINITION",
)
def test_linked_occurrence_configuration_uses_shared_definition(
    native_case, forge_session, native_session, native_query, snapshot_examples
):
    """Given: A configured child and a linked occurrence of that child.
    When: Switch the saved table through the linked feature reference.
    Then: The shared definition has one cut and both occurrences share its state.
    """
    output, command = native_case("configured_component")
    with forge_session(output, command) as (forge, backend):
        model = forge.load_file_model(
            snapshot_examples / "configured_component/model.py"
        )
        execution = forge.execute(model)
        parts = {part.occurrence_name: part for part in execution.created_components}
        child = parts["Left"]
        (copy,) = execution.created_occurrences
        assert copy.component == child.component
        assert copy.source == child.occurrence
        (identity,) = execution.created_features
        tree = native_query(backend, "component.list", {})
        definition = next(
            node for node in tree["components"] if node["id"] == child.component
        )
        assert definition["bodies"] == list(child.bodies)
        expected_ids = {child.occurrence, copy.occurrence}
        assert {item["id"] for item in definition["occurrences"]} == expected_ids
        forge.save(output / "model.sc")
    with native_session(output, command, "reopen-session.json") as backend:
        query = native_query
        query(backend, "doc.open", {"path": str(output / "model.sc")})
        for row, size, suppressed in (
            ("Small", 60, True),
            ("Large", 100, False),
            ("Medium", 80, True),
        ):
            result = query(backend, "config.activate", {"row": row})
            assert result["errors"] == [] and result["matches"]
            assert (
                query(backend, "timeline.inspect", {"feature": identity})["suppressed"]
                is suppressed
            )
            current = query(backend, "component.list", {})
            same = next(
                node for node in current["components"] if node["id"] == child.component
            )
            assert same["bodies"] == definition["bodies"]
            assert same["occurrences"] == definition["occurrences"]
            bodies = backend.measure()
            assert len(bodies) in (1, 2)
            volume = (size * 20 - (0 if suppressed else math.pi * 2.5**2)) * 4
            assert all(body.closed for body in bodies)
            assert [body.volume_mm3 for body in bodies] == pytest.approx(
                [volume] * len(bodies)
            )
        backend.save(output / "restored.sc")
    (output / "ir.json").write_text(json.dumps(model.to_dict(), indent=2))
    (output / "execution.json").write_text(
        json.dumps({**asdict(execution), "status": "passed"}, indent=2)
    )
    (output / "verification.json").write_text(
        json.dumps(
            {
                "result": "passed",
                "execution_id": execution.execution_id,
                "observed": [asdict(body) for body in bodies],
                "definition_body_count": len(definition["bodies"]),
                "occurrence_count": len(expected_ids),
                "measured_body_count": len(bodies),
            },
            indent=2,
        )
    )


@pytest.mark.verifies(
    "VER-CONFIG-PUBLIC-SIZE-EXAMPLE",
    id="TEST-CONFIG-PUBLIC-SIZE-EXAMPLE",
)
def test_public_configured_body_example(
    native_case,
    forge_session,
    native_session,
    native_query,
    snapshot_examples,
    write_model_evidence,
):
    """Given: The public size-table example.
    When: Activate both saved rows and restore Medium.
    Then: Record matching native execution and independent geometry evidence.
    """
    output, command = native_case("configured_body")
    with forge_session(output, command) as (forge, backend):
        model = forge.load_file_model(snapshot_examples / "configured_body/model.py")
        execution = forge.execute(model)
        _verify_size_table(backend, 80)
        forge.save(output / "model.sc")
    with native_session(output, command, "reopen-session.json") as backend:
        query = native_query
        query(backend, "doc.open", {"path": str(output / "model.sc")})
        for row, size in (("Small", 60), ("Medium", 80)):
            result = query(backend, "config.activate", {"row": row})
            assert result["errors"] == [] and result["matches"]
            _verify_size_table(backend, size)
            preview = backend.screenshot(
                view="iso", width=720, height=540, grid=False, axes=False
            )
            assert preview.startswith(b"\\x89PNG\\r\\n\\x1a\\n")
            (output / f"preview-{row.lower()}.png").write_bytes(preview)
            if row == "Medium":
                (output / "preview.png").write_bytes(preview)
        (body,) = backend.measure()
        backend.save(output / "restored.sc")
        write_model_evidence(output, model, execution, body, backend)


def _verify_size_table(backend, size):
    (body,) = backend.measure()
    assert body.closed
    assert body.minimum == pytest.approx((-size / 2, -10, -2))
    assert body.maximum == pytest.approx((size / 2, 10, 2))
    assert body.volume_mm3 == pytest.approx(size * 80)
