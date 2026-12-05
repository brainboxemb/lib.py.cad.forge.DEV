"""Native omitted-direction drilling: actual receiver, not nominal bounds."""

import math

import pytest

from forge import Anchor, Box, ForgeError, Hole, Parameter
from forge.ir.model import ModelIR


@pytest.mark.parametrize(
    ("rotation", "entry"),
    [(0, (0, 0, 5)), (0, (0, 0, -5)), (90, (5, 0, 0)), (90, (-5, 0, 0))],
)
@pytest.mark.verifies("VER-DRILL-NORMAL-NATIVE", id="TEST-DRILL-NORMAL-NATIVE")
def test_inward_native_normal(rotation, entry, native_case, forge_session):
    """Given: A plate and an entry on its actual planar face after rotation.
    When: Drill through all with direction omitted.
    Then: The volume and native target are correct without explicit direction.
    """
    output, command = native_case(f"inferred_hole_{rotation}_{entry}")
    body = Box(60, 40, 10, name="Plate")
    if rotation:
        body = body.rotate(y=rotation)
    model = body + Hole(d=6, through_all=True).at(*entry)
    with forge_session(output, command) as (forge, backend):
        forge.execute(ModelIR((model.to_ir(),)))
        (actual,) = forge.measure()
        assert actual.closed
        assert actual.volume_mm3 == pytest.approx(24000 - math.pi * 9 * 10)
        params = backend.last_commands[-1].to_dict()["params"]
        assert "direction" not in params
        assert "depth" not in params
        assert params["targets"] == ["Plate"]


@pytest.mark.parametrize("entry", [(0, 0, 20), (30, 0, 5), (30, 20, 5)])
@pytest.mark.verifies("VER-DRILL-BAD-ENTRY-NATIVE", id="TEST-DRILL-BAD-ENTRY-NATIVE")
def test_undefined_or_ambiguous_native_normal_fails_closed(
    entry, native_case, forge_session
):
    """Given: An entry off the plate, on an edge or at a corner.
    When: Request native drilling with no explicit direction.
    Then: Execution rejects the undefined or ambiguous normal.
    """
    output, command = native_case(f"inferred_hole_invalid_{entry}")
    body = Box(60, 40, 10, name="Plate")
    model = body + Hole(d=6, through_all=True).at(*entry)
    with (
        forge_session(output, command) as (forge, _),
        pytest.raises(ForgeError) as caught,
    ):
        forge.execute(ModelIR((model.to_ir(),)))
    assert caught.value.phase == "backend_execution"


@pytest.mark.verifies("VER-DRILL-ABSOLUTE-EDIT", id="TEST-DRILL-ABSOLUTE-EDIT")
def test_symbolic_absolute_entry_keeps_native_expression_after_reopen(
    native_case, native_query, forge_session
):
    """Given: A through-hole with symbolic absolute entry on an anchored plate.
    When: Save, reopen and edit height and entry position.
    Then: Native expressions, volume and the measured hole center agree.
    """
    output, command = native_case("native_inferred_symbolic_entry")
    height = Parameter("height_mm", 10)
    x = Parameter("entry_x_mm", 5)
    plate = Box(60, 40, height, anchor=Anchor.BOTTOM, name="Plate")
    model = plate + Hole(r=3, through_all=True).at(x, 0, height)
    design = output / "model.sc"
    with forge_session(output, command) as (forge, backend):
        forge.execute(ModelIR((model.to_ir(),)))
        params = backend.last_commands[-1].to_dict()["params"]
        assert params["position"] == ["entry_x_mm", 0, "height_mm"]
        assert "direction" not in params
        forge.save(design)
    with forge_session(output, command, "reopen-session.json") as (fresh, reopened):
        native_query(reopened, "doc.open", {"path": str(design.resolve())})
        for name, value in (("height_mm", 12), ("entry_x_mm", 10)):
            response = native_query(
                reopened, "parameters.change", {"name": name, "expression": value}
            )
            assert response["errors"] == []
        (body,) = fresh.measure()
        assert body.closed
        assert body.volume_mm3 == pytest.approx((60 * 40 - math.pi * 9) * 12)
        faces = native_query(reopened, "model.faces", {"body": body.name})["faces"]
        centers = {
            tuple(round(v, 6) for v in face["cylinder"]["origin"][:2])
            for face in faces
            if face.get("cylinder") and face["cylinder"]["radius"] == pytest.approx(3)
        }
        assert centers == {(10, 0)}
