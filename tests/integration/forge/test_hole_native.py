"""Qualify actual receiver-local native hole geometry."""

import json
import math
from dataclasses import asdict
from pathlib import Path

import pytest

from forge import Box, Faces, Hole, Parameter, Vector, feature
from forge.backend.solidcraft import SolidCraftBackend
from forge.forge import Forge
from forge.ir.model import ModelIR


@pytest.mark.parametrize("depth", [None, 4])
@pytest.mark.verifies("VER-DRILL-DEPTH-EDIT", id="TEST-DRILL-DEPTH-EDIT")
def test_native_hole(depth, native_case, native_query):
    """Given: A composite plate and a blind or through-all hole.
    When: Execute, save, reopen and change the diameter.
    Then: Independent removed volumes agree before and after the edit.
    """
    output, command = native_case("native_hole_" + str(depth))
    body = Box(60, 40, 8, name="Plate") + Box(30, 30, 14).move(z=11)
    drilled = body + Hole(
        d=Parameter("hole_d_mm", 6), depth=depth, direction=Vector(0, 0, -1)
    ).at(0, 0, 18)
    forge = Forge()
    backend = SolidCraftBackend(command, workspace=output)
    forge.configure_backend(backend)
    length = 22 if depth is None else 4
    total = 60 * 40 * 8 + 30 * 30 * 14
    with forge:
        forge.execute(ModelIR((drilled.to_ir(),)))
        (before,) = forge.measure()
        assert before.name == "Plate"
        assert before.closed
        assert before.volume_mm3 == pytest.approx(total - math.pi * 9 * length)
        assert backend.last_commands[-1].to_dict()["command"] == "solid.hole"
        forge.save(output / "model.sc")
    fresh = Forge()
    reopened = SolidCraftBackend(command, workspace=output)
    fresh.configure_backend(reopened)
    with fresh:
        native_query(reopened, "doc.open", {"path": str(output / "model.sc")})
        changed = native_query(
            reopened, "parameters.change", {"name": "hole_d_mm", "expression": 8}
        )
        assert changed["errors"] == []
        (after,) = fresh.measure()
        assert after.volume_mm3 == pytest.approx(total - math.pi * 16 * length)


@pytest.mark.parametrize(
    "kind", ["simple", "counterbore", "countersink", "threaded", "face"]
)
@pytest.mark.verifies("VER-DRILL-VARIANTS", id="TEST-DRILL-VARIANTS")
def test_native_hole_variants(kind, native_case):
    """Given: Five documented single-hole examples.
    When: Execute each public model and save its native design.
    Then: Exact IR and analytic closed-body volume agree.
    """
    case = "hole_" + kind
    output, command = native_case(case)
    folder = Path(__file__).resolve().parents[3] / "examples" / case
    if kind in {"simple", "face"}:
        expected_removed = math.pi * 9 * 10
    elif kind == "counterbore":
        expected_removed = math.pi * (36 * 3 + 9 * 7)
    elif kind == "countersink":
        expected_removed = math.pi * (3 * (36 + 18 + 9) / 3 + 9 * 7)
    else:
        expected_removed = math.pi * 2.5**2 * 10
    forge = Forge()
    backend = SolidCraftBackend(command, workspace=output)
    forge.configure_backend(backend)
    model = forge.load_file_model(folder / "model.py")
    assert model.to_dict() == json.loads((folder / "expected-ir.yml").read_text())
    with forge:
        result = forge.execute(model)
        (body,) = forge.measure()
        assert body.name == "Plate"
        assert body.closed
        assert body.volume_mm3 == pytest.approx(24000 - expected_removed)
        forge.save(output / "model.sc")
        forge.screenshot(output / "preview.png")
    (output / "ir.json").write_text(json.dumps(model.to_dict(), indent=2))
    (output / "execution.json").write_text(
        json.dumps({**asdict(result), "status": "passed"}, indent=2)
    )
    (output / "verification.json").write_text(
        json.dumps(
            {
                "result": "passed",
                "execution_id": result.execution_id,
                "bodies": [asdict(body)],
            },
            indent=2,
        )
    )
    (output / "session.json").write_text(json.dumps(backend.trace, indent=2))


@pytest.mark.verifies("VER-DRILL-FACE-EDIT", id="TEST-DRILL-FACE-EDIT")
def test_face_hole_follows_upstream_height(native_case, native_query):
    """Given: A face-attached blind hole in a parameterized plate.
    When: Change the upstream height in the active design.
    Then: Independent volume retains the same blind removal.
    """
    output, command = native_case("hole_face_parameter")
    plate = Box(60, 40, Parameter("height_mm", 10), name="Plate")
    model = plate + Hole(d=6, depth=4).on(plate.top)
    forge = Forge()
    backend = SolidCraftBackend(command, workspace=output)
    forge.configure_backend(backend)
    with forge:
        forge.execute(ModelIR((model.to_ir(),)))
        (before,) = forge.measure()
        assert before.volume_mm3 == pytest.approx(24000 - math.pi * 9 * 4)
        changed = native_query(
            backend, "parameters.change", {"name": "height_mm", "expression": 14}
        )
        assert changed["errors"] == []
        (after,) = forge.measure()
        assert after.volume_mm3 == pytest.approx(33600 - math.pi * 9 * 4)


@pytest.mark.parametrize("placement", ["absolute", "face"])
@pytest.mark.verifies("VER-DRILL-PATTERN", id="TEST-DRILL-PATTERN")
def test_named_hole_pattern(placement, native_case, native_query):
    """Given: An absolute or face-attached named seed hole.
    When: Execute the linear pattern and save the native design.
    Then: Exact three bore centers and analytic plate volume agree.
    """
    output, command = native_case("native_hole_pattern_" + placement)
    plate = Box(80, 40, 10, name="Plate")
    operation = (
        Hole(d=6, direction=Vector(0, 0, -1)).at(-20, 0, 5)
        if placement == "absolute"
        else Hole(d=6).on(plate.top, x=-20)
    )
    with feature("mounting_hole") as mounting_hole:
        drilled = plate + operation
    model = drilled.linear_pattern(feature=mounting_hole, count=3, spacing=20)
    forge = Forge()
    backend = SolidCraftBackend(command, workspace=output)
    forge.configure_backend(backend)
    with forge:
        forge.execute(ModelIR((model.to_ir(),)))
        (body,) = forge.measure()
        assert body.name == "Plate"
        assert body.closed
        assert body.volume_mm3 == pytest.approx(32000 - 3 * math.pi * 9 * 10)
        faces = native_query(backend, "model.faces", {"body": body.name})["faces"]
        centers = {
            tuple(round(v, 6) for v in face["cylinder"]["origin"][:2])
            for face in faces
            if face.get("cylinder") and face["cylinder"]["radius"] == pytest.approx(3)
        }
        assert centers == {(-20, 0), (0, 0), (20, 0)}
        forge.save(output / "model.sc")


@pytest.mark.verifies("VER-DRILL-TARGET-NATIVE", id="TEST-DRILL-TARGET-NATIVE")
def test_rotated_face_hole_and_independent_target(native_case):
    """Given: A rotated plate and independent neighbor.
    When: Drill the plate's explicit right face.
    Then: Only the target loses the expected hole volume.
    """
    output, command = native_case("native_hole_rotated")
    plate = Box(60, 40, 10, name="Plate").rotate(y=90)
    neighbor = Box(10, 40, 60, name="Neighbor").move(x=20)
    model = plate + Hole(d=6).on(plate.face(Faces.RIGHT))
    forge = Forge()
    backend = SolidCraftBackend(command, workspace=output)
    forge.configure_backend(backend)
    with forge:
        forge.execute(ModelIR((neighbor.to_ir(), model.to_ir())))
        bodies = {body.name: body for body in forge.measure()}
        assert bodies["Plate"].volume_mm3 == pytest.approx(24000 - math.pi * 9 * 10)
        assert bodies["Neighbor"].volume_mm3 == pytest.approx(24000)
        assert all(body.closed for body in bodies.values())
