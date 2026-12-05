"""Public Boolean root selections with independent geometry and saved edits."""

import math

import pytest

from forge import Edges, Faces, Parameter, Plane, Rectangle2D, Sketch, half
from forge.backend.solidcraft.commands.edge_modifier import EdgeModifierCommand
from forge.ir.model import ModelIR


@pytest.mark.verifies("VER-JOINEDGE-NATIVE-FILLET", id="TEST-JOINEDGE-NATIVE-FILLET")
def test_mirrored_join_roots_survive_later_joins_and_saved_edit(
    native_case, forge_session, native_query
):
    """Given: A base, two mirrored retaining lips and later mirrored lugs.
    When: Fillet the two concave roots by named operand faces and edit height.
    Then: One closed body retains both exact cylinder locations and analytic volume.
    """
    height = Parameter("height_mm", 20)
    with Sketch("Base profile", plane=Plane.XY) as base:
        Rectangle2D(10, 10).move(-5, -5)
    body = base.extrude(height, name="Base")

    with Sketch("Lip profile", plane=Plane.XY, offset=half(height - 16)) as lip:
        Rectangle2D(6, 3).move(2, -6.5)
    lip_y = lip.extrude(16, name="LipY")
    lip_x = lip_y.copy(name="LipX").rotate(z=90).mirror(Plane.YZ)

    with Sketch("Lug profile", plane=Plane.XY, offset=half(height - 10)) as lug:
        Rectangle2D(2, 2).move(3, -8)
    lug_y = lug.extrude(10, name="LugY")
    lug_x = lug_y.copy(name="LugX").rotate(z=90).mirror(Plane.YZ)

    body = body + lip_y + lip_x + lug_y + lug_x
    model = body.fillet(
        0.8,
        edges=(
            Edges.between("Base", "LipY", faces=(Faces.RIGHT, Faces.BACK))
            + Edges.between("Base", "LipX", faces=(Faces.BACK, Faces.RIGHT))
        ),
    )
    output, command = native_case("boolean_join_roots")
    with forge_session(output, command) as (forge, backend):
        forge.execute(ModelIR((model.to_ir(),)))
        (modifier,) = [
            item
            for item in backend.last_commands
            if isinstance(item, EdgeModifierCommand)
        ]
        assert len(modifier.references) == 2
        _verify(forge, backend, native_query, 20)
        forge.save(output / "model.sc")

    with forge_session(output, command, "reopen-session.json") as (fresh, reopened):
        native_query(reopened, "doc.open", {"path": str(output / "model.sc")})
        _verify(fresh, reopened, native_query, 20)
        result = native_query(
            reopened, "parameters.change", {"name": "height_mm", "expression": 22}
        )
        assert result["errors"] == []
        _verify(fresh, reopened, native_query, 22)
        fresh.save(output / "edited.sc")


@pytest.mark.verifies("VER-JOINEDGE-NATIVE-CHAMFER", id="TEST-JOINEDGE-NATIVE-CHAMFER")
def test_scoped_join_root_chamfer(native_case, forge_session, native_query):
    """Given: A named base and independently realized asymmetric retaining lip.
    When: Chamfer the actual concave root by the two named operand faces.
    Then: The exact diagonal plane and added triangular material agree.
    """
    with Sketch("Base profile", plane=Plane.XY) as base:
        Rectangle2D(10, 10).move(-5, -5)
    body = base.extrude(20, name="Base")
    with Sketch("Lip profile", plane=Plane.XY, offset=2) as lip:
        Rectangle2D(6, 3).move(2, -6.5)
    tool = lip.extrude(16, name="Lip")
    model = (body + tool).chamfer(
        0.8, edges=Edges.between("Base", "Lip", faces=(Faces.RIGHT, Faces.BACK))
    )
    output, command = native_case("scoped_join_root_chamfer")
    with forge_session(output, command) as (forge, backend):
        forge.execute(ModelIR((model.to_ir(),)))
        (actual,) = forge.measure()
        assert actual.closed and actual.name == "Base"
        assert actual.volume_mm3 == pytest.approx(2000 + 5 * 3 * 16 + 0.8**2 * 16 / 2)
        assert actual.minimum == pytest.approx((-10, -10, 0))
        assert actual.maximum == pytest.approx((5, 0, 20))
        faces = native_query(backend, "model.faces", {"body": "Base"})["faces"]
        (bevel,) = [
            face
            for face in faces
            if face.get("plane_normal")
            and abs(face["plane_normal"][0]) > 1e-6
            and abs(face["plane_normal"][1]) > 1e-6
        ]
        assert bevel["plane_normal"] == pytest.approx(
            (math.sqrt(0.5), math.sqrt(0.5), 0), abs=1e-6
        )
        assert bevel["centroid"] == pytest.approx((0.4, -4.6, 10), abs=1e-6)
        assert bevel["area"] == pytest.approx(0.8 * math.sqrt(2) * 16)
        forge.save(output / "model.sc")


def _verify(forge, backend, query, height):
    # Independent material volume: base, two exposed lips, two exposed lugs
    # and two concave quarter-circle additions. Opposite roots would have
    # identical volume, so separately check both expected cylindrical axes.
    expected = 100 * height + 2 * 5 * 3 * 16 + 2 * 2 * 1 * 10
    expected += 2 * (1 - math.pi / 4) * 0.8**2 * 16
    (body,) = forge.measure()
    assert body.closed and body.name == "Base"
    assert body.volume_mm3 == pytest.approx(expected, abs=1e-5)
    assert body.minimum == pytest.approx((-10, -10, 0))
    assert body.maximum == pytest.approx((5, 5, height))

    faces = query(backend, "model.faces", {"body": "Base"})["faces"]
    cylinders = [face["cylinder"] for face in faces if face.get("cylinder")]
    assert len(cylinders) == 2
    for cylinder in cylinders:
        assert cylinder["radius"] == pytest.approx(0.8)
        assert abs(cylinder["axis"][2]) == pytest.approx(1)
    centers = sorted(tuple(cylinder["origin"][:2]) for cylinder in cylinders)
    assert centers[0] == pytest.approx((-4.2, 0.8))
    assert centers[1] == pytest.approx((0.8, -4.2))
