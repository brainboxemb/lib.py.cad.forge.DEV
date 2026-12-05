"""Native Forge proof of one detached multi-region finite cut (#440)."""

import pytest

from forge import Anchor, Box, Direction, Parameter, Plane, Rectangle2D, Sketch
from forge.ir import ModelIR


@pytest.mark.verifies("VER-EXTRUDE-DETACHED-NATIVE", id="TEST-EXTRUDE-DETACHED-NATIVE")
def test_detached_multi_profile_cut_saved_edit(
    native_case, forge_session, native_query
):
    """Given: A 40 x 30 plate and two disjoint rectangular blind cavities.
    When: Cut both regions once, reopen and edit plate height and cut depth.
    Then: One closed receiver keeps both cavity locations and analytic volume.
    """
    height = Parameter("height_mm", 10)
    depth = Parameter("depth_mm", 3)
    plate = Box(40, 30, height, anchor=Anchor.BOTTOM, name="Plate")
    with Sketch("Recesses", plane=Plane.XY, offset=height) as sketch:
        Rectangle2D(6, 4).move(x=-10)
        Rectangle2D(8, 3).move(x=10)
    plate = plate - sketch.extrude(depth, dir=Direction.NEGATIVE)

    output, command = native_case("detached_multi_profile_cut")
    design = output / "model.sc"
    with forge_session(output, command) as (forge, backend):
        result = forge.execute(ModelIR((plate.to_ir(),)))
        assert result.created_bodies == ("Plate",)
        (sketch_id,) = result.created_sketches
        commands = [item.to_dict() for item in backend.last_commands]
        (cut,) = [item for item in commands if item["command"] == "solid.extrude"]
        assert cut["params"]["operation"] == "cut"
        assert cut["params"]["targets"] == ["Plate"]
        assert not any(item["command"] == "solid.combine" for item in commands)
        _verify(forge, backend, native_query, sketch_id, 10, 3)
        forge.save(design)

    with forge_session(output, command, "reopen-session.json") as (fresh, reopened):
        native_query(reopened, "doc.open", {"path": str(design)})
        _verify(fresh, reopened, native_query, sketch_id, 10, 3)
        for name, value, dimensions in (
            ("height_mm", 12, (12, 3)),
            ("depth_mm", 4, (12, 4)),
            ("height_mm", 10, (10, 4)),
            ("depth_mm", 3, (10, 3)),
        ):
            change = native_query(
                reopened, "parameters.change", {"name": name, "expression": value}
            )
            assert change["errors"] == []
            _verify(fresh, reopened, native_query, sketch_id, *dimensions)


def _verify(forge, backend, query, sketch_id, height, depth):
    (body,) = forge.measure()
    assert body.name == "Plate" and body.closed
    assert body.minimum == pytest.approx((-20, -15, 0))
    assert body.maximum == pytest.approx((20, 15, height))
    assert body.volume_mm3 == pytest.approx(40 * 30 * height - 48 * depth)
    frame = query(backend, "sketch.inspect", {"sketch": sketch_id})["plane"]
    assert frame["origin"] == pytest.approx((0, 0, height))
    faces = query(backend, "model.faces", {"body": body.name})["faces"]
    xs = []
    ys = []
    floors = []
    for face in faces:
        normal = face.get("plane_normal")
        if normal is None:
            continue
        x, y, z = face["point"]
        if abs(normal[0]) == pytest.approx(1) and -19 < x < 19:
            xs.append(x)
        if abs(normal[1]) == pytest.approx(1) and -14 < y < 14:
            ys.append(y)
        if abs(normal[2]) == pytest.approx(1) and z == pytest.approx(height - depth):
            floors.append(x)
    assert sorted(xs) == pytest.approx([-13, -7, 6, 14])
    assert sorted(ys) == pytest.approx([-2, -1.5, 1.5, 2])
    left, right = sorted(floors)
    assert -13 <= left <= -7 and 6 <= right <= 14
