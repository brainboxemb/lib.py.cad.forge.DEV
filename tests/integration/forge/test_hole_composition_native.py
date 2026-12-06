"""Native geometry and saved edits for the public reusable hole API."""

import json
import math
from dataclasses import asdict

import pytest

from cbpf import (
    CountersinkHole,
    Direction,
    Hole,
    Parameter,
    Plane,
    Polygon2D,
    Sketch,
    Vector,
)
from cbpf.backend.solidcraft import SolidCraftBackend
from cbpf.forge import Forge
from cbpf.ir.model import ModelIR


@pytest.mark.verifies("VER-SC-HOLE-NATIVE-SEATS", id="TEST-SC-HOLE-NATIVE-SEATS")
def test_native_composed_seat_on_orthogonal_arms(native_case, native_query):
    """Given: A reusable four-hole seat on two perpendicular support arms.
    When: Apply four seats, reopen the model and edit eight inputs in turn.
    Then: Receiver, directions, bounds, volume and seat surfaces agree.
    """
    output, command = native_case("hole_composition_seats")
    wall = Parameter("wall_mm", 12)
    recess = Parameter("recess_mm", 1)
    head = Parameter("head_d_mm", 10.4)
    bore = Parameter("bore_d_mm", 5.4)
    relief = Parameter("relief_mm", 0.2)
    spacing = Parameter("spacing_mm", 18)
    first = Parameter("first_bolt_mm", 24)
    bolt_y = Parameter("bolt_y_mm", 0)
    with Sketch("L support", plane=Plane.XZ) as sketch:
        Polygon2D([(-wall, -70), (0, -70), (0, 0), (70, 0), (70, wall), (-wall, wall)])
    body = sketch.extrude(30, dir=Direction.BOTH, name="Support")
    seat = (
        Hole(d=head, depth=recess, direction=Vector(0, 0, -1)).at(0, 0, 0)
        + CountersinkHole(
            d=bore,
            countersink_d=head,
            depth=wall - recess,
            direction=Vector(0, 0, -1),
        ).at(0, 0, -recess)
        + Hole(d=head + 2 * relief, depth=relief, direction=Vector(0, 0, -1)).at(
            0, 0, 0
        )
        + Hole(d=bore + 2 * relief, depth=relief, direction=Vector(0, 0, 1)).at(
            0, 0, -wall
        )
    )
    for bolt in (first, first + spacing):
        body = body + seat.copy().at(bolt, bolt_y, wall)
        body = body + seat.copy().rotate(y=-90).at(-wall, bolt_y, -bolt)

    forge = Forge()
    backend = SolidCraftBackend(command, workspace=output)
    forge.configure_backend(backend)
    with forge:
        try:
            result = forge.execute(ModelIR((body.to_ir(),)))
            assert result.created_bodies == ("Support",)
            commands = [c.to_dict() for c in backend.last_commands]
            holes = [c["params"] for c in commands if c["command"] == "solid.hole"]
            assert len(holes) == 16
            assert not any(c["command"] == "solid.combine" for c in commands)
            assert all(c["targets"] == ["Support"] for c in holes)
            directions = [[0, 0, -1]] * 3 + [[0, 0, 1]]
            rotated_directions = [[1, 0, 0]] * 3 + [[-1, 0, 0]]
            assert [h["direction"] for h in holes] == (
                directions + rotated_directions
            ) * 2
            _verify_seats(
                forge, backend, native_query, 12, 1, 10.4, 5.4, 0.2, 24, 18, 0
            )
            forge.save(output / "model.sc")
            forge.screenshot(output / "preview.png")
        finally:
            _write(output, "session", backend.trace)
    fresh = Forge()
    reopened = SolidCraftBackend(command, workspace=output)
    fresh.configure_backend(reopened)
    with fresh:
        try:
            native_query(reopened, "doc.open", {"path": str(output / "model.sc")})
            values = [12, 1, 10.4, 5.4, 0.2, 24, 18, 0]
            _verify_seats(fresh, reopened, native_query, *values)
            edits = (
                ("wall_mm", 14),
                ("recess_mm", 1.2),
                ("head_d_mm", 11),
                ("bore_d_mm", 6),
                ("relief_mm", 0.3),
                ("first_bolt_mm", 25),
                ("spacing_mm", 20),
                ("bolt_y_mm", 2),
            )
            for index, (name, value) in enumerate(edits):
                _edit(reopened, native_query, name, value)
                values[index] = value
                _verify_seats(fresh, reopened, native_query, *values)
            fresh.save(output / "edited.sc")
        finally:
            _write(output, "reopen-session", reopened.trace)


@pytest.mark.verifies("VER-SC-HOLE-PUBLIC-EXAMPLE", id="TEST-SC-HOLE-PUBLIC-EXAMPLE")
def test_native_hole_composition_documented_example(native_case, snapshot_examples):
    """Given: The executable public example and its expected neutral model.
    When: Load and execute the example through Forge and save its evidence.
    Then: Exact IR, two hole positions and analytic plate volume agree.
    """
    output, command = native_case("hole_composition")
    folder = snapshot_examples / "hole_composition"
    forge = Forge()
    backend = SolidCraftBackend(command, workspace=output)
    forge.configure_backend(backend)
    model = forge.load_file_model(folder / "model.py")
    assert model.to_dict() == json.loads((folder / "expected-ir.yml").read_text())
    with forge:
        result = forge.execute(model)
        (body,) = forge.measure()
        assert body.name == "Plate" and body.closed
        assert body.volume_mm3 == pytest.approx(24000 - 2 * math.pi * 9 * 10)
        holes = [
            c.to_dict()["params"]
            for c in backend.last_commands
            if c.to_dict()["command"] == "solid.hole"
        ]
        assert [h["position"] for h in holes] == [[5, -5, 5], [5, 5, 5]]
        forge.save(output / "model.sc")
        forge.screenshot(output / "preview.png")
    _write(output, "ir", model.to_dict())
    _write(output, "execution", {**asdict(result), "status": "passed"})
    _write(
        output,
        "verification",
        {
            "result": "passed",
            "execution_id": result.execution_id,
            "bodies": [asdict(body)],
        },
    )
    _write(output, "session", backend.trace)


def _verify_seats(
    forge, backend, query, wall, recess, head, bore, relief, first, spacing, y
):
    (body,) = forge.measure()
    assert body.name == "Support" and body.closed
    assert body.minimum == pytest.approx((-wall, -15, -70))
    assert body.maximum == pytest.approx((70, 15, wall))
    r, b = head / 2, bore / 2
    cone_h = r - b
    removed = math.pi * (
        r**2 * recess
        + cone_h * (r**2 + r * b + b**2) / 3
        + b**2 * (wall - recess - cone_h)
        + relief * ((r + relief) ** 2 - r**2 + (b + relief) ** 2 - b**2)
    )
    assert body.volume_mm3 == pytest.approx(
        30 * (140 * wall + wall**2) - 4 * removed, abs=1e-4, rel=0
    )
    faces = query(backend, "model.faces", {"body": "Support"})["faces"]
    all_cylinders = [face["cylinder"] for face in faces if face.get("cylinder")]
    cylinders = [c for c in all_cylinders if c["radius"] == pytest.approx(b)]
    assert len(cylinders) == 4
    for bolt in (first, first + spacing):
        assert any(c["origin"][:2] == pytest.approx((bolt, y)) for c in cylinders)
        assert any(c["origin"][1:] == pytest.approx((y, -bolt)) for c in cylinders)

    # Each seat has a head, bore and two relief cylinders, plus one cone.
    assert len(all_cylinders) == 16
    for radius in (r, b, r + relief, b + relief):
        matching = [
            c
            for c in all_cylinders
            if c["radius"] == pytest.approx(radius, abs=1e-6, rel=0)
        ]
        _verify_seat_centers(matching, "origin", first, spacing, y)

    cones = [face["cone"] for face in faces if face.get("cone")]
    _verify_seat_centers(cones, "apex", first, spacing, y)
    for cone in cones:
        assert cone["half_angle_deg"] == pytest.approx(45, abs=1e-6, rel=0)
        # A 45-degree half-angle places the apex one head radius past
        # the recessed head plane, measured along the drilling axis.
        if abs(cone["axis"][0]) == pytest.approx(1, abs=1e-6, rel=0):
            assert cone["apex"][0] == pytest.approx(-wall + recess + r, abs=1e-6, rel=0)
        else:
            assert cone["apex"][2] == pytest.approx(wall - recess - r, abs=1e-6, rel=0)


def _verify_seat_centers(surfaces, point_key, first, spacing, y):
    """Match one surface per seat using axis and transverse coordinates."""
    assert len(surfaces) == 4
    x_axis, z_axis = [], []
    for surface in surfaces:
        axis = tuple(abs(value) for value in surface["axis"])
        point = surface[point_key]
        assert point[1] == pytest.approx(y, abs=1e-6, rel=0)
        if axis == pytest.approx((1, 0, 0), abs=1e-6, rel=0):
            x_axis.append(point[2])
        else:
            assert axis == pytest.approx((0, 0, 1), abs=1e-6, rel=0)
            z_axis.append(point[0])
    assert sorted(x_axis) == pytest.approx([-first - spacing, -first], abs=1e-6, rel=0)
    assert sorted(z_axis) == pytest.approx([first, first + spacing], abs=1e-6, rel=0)


def _edit(backend, query, name, value):
    changed = query(backend, "parameters.change", {"name": name, "expression": value})
    assert changed["errors"] == []


def _write(output, label, value):
    (output / (label + ".json")).write_text(json.dumps(value, indent=2))
