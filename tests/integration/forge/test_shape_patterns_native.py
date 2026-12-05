"""Native geometry and parameter-edit evidence for body and feature patterns."""

import json
import math
from dataclasses import asdict

import pytest

from forge import Axis, Box, Hole, Parameter, Polygon2D, Sketch
from forge.ir.model import ModelIR


@pytest.mark.parametrize(
    "kind", ["linear", "rectangular", "circular", "feature", "path"]
)
@pytest.mark.verifies("VER-SOLPAT-NATIVE-EXAMPLES", id="TEST-SOLPAT-NATIVE-EXAMPLES")
def test_shape_pattern(
    kind, native_case, native_query, forge_session, snapshot_examples
):
    """Given: A documented body or feature pattern with symbolic count or pitch.
    When: Execute, save, reopen and edit the driving count or pitch.
    Then: Exact counts, centers, volumes, path bounds and feature holes agree.
    """
    name = f"shape_pattern_{kind}"
    output, command = native_case(name)
    folder = snapshot_examples / name
    with forge_session(output, command) as (forge, backend):
        model = forge.load_file_model(folder / "model.py")
        assert model.to_dict() == json.loads((folder / "expected-ir.yml").read_text())
        result = forge.execute(model)
        before = forge.measure()
        _verify(before, kind, 4)
        if kind == "feature":
            _assert_hole_centers(backend, native_query, before[0].name, 4)
        if kind == "path":
            assert _centers(before) == {(0, 0, 0), (30, 0, 0), (60, 0, 0), (90, 0, 0)}
        forge.save(output / "model.sc")
        forge.screenshot(output / "preview.png")
    with forge_session(output, command, "reopen-session.json") as (fresh, reopened):
        native_query(reopened, "doc.open", {"path": str(output / "model.sc")})
        change = (
            {"name": "pitch_mm", "expression": 50}
            if kind == "path"
            else {"name": "count_count", "expression": 6}
        )
        changed = native_query(reopened, "parameters.change", change)
        assert changed["errors"] == []
        after = fresh.measure()
        _verify(after, kind, 4 if kind == "path" else 6)
        if kind == "feature":
            _assert_hole_centers(reopened, native_query, after[0].name, 6)
        if kind == "path":
            assert _centers(after) == {(0, 0, 0), (50, 0, 0), (100, 0, 0), (120, 30, 0)}
        fresh.save(output / "edited.sc")
    (output / "ir.json").write_text(json.dumps(model.to_dict(), indent=2))
    (output / "execution.json").write_text(
        json.dumps({**asdict(result), "status": "passed"}, indent=2)
    )
    (output / "verification.json").write_text(
        json.dumps(
            {
                "result": "passed",
                "execution_id": result.execution_id,
                "bodies": [asdict(b) for b in before],
                "edited": [asdict(b) for b in after],
            },
            indent=2,
        )
    )


@pytest.mark.verifies("VER-SOLPAT-CIRCULAR-PHASE", id="TEST-SOLPAT-CIRCULAR-PHASE")
def test_partial_circular_body_phase(native_case, forge_session):
    """Given: Three independent radial seeds in separate Z bands.
    When: Pattern a partial arc with start, center and reversed center alignment.
    Then: Every center and original identity matches independent angular values.
    """
    rows = (
        ("StartSeed", 0, "start", False, 3, (0, 60, 120)),
        ("CenterSeed", 20, "center", False, 4, (-40, 0, 40, 80)),
        ("ReverseSeed", 40, "center", True, 4, (-80, -40, 0, 40)),
    )
    shapes = []
    expected = set()
    for name, z, alignment, reverse, count, angles in rows:
        seed = Box(4, 4, 4, name=name).move(x=30, z=z)
        shapes.append(
            seed.circular_pattern(
                count=count,
                angle=120,
                axis=Axis.Z,
                alignment=alignment,
                reversed=reverse,
            )
        )
        expected.update(
            (
                round(30 * math.cos(math.radians(angle)), 6),
                round(30 * math.sin(math.radians(angle)), 6),
                z,
            )
            for angle in angles
        )
    output, command = native_case("partial_circular_body_phase")
    with forge_session(output, command) as (forge, _):
        forge.execute(ModelIR(tuple(shape.to_ir() for shape in shapes)))
        bodies = forge.measure()
        assert len(bodies) == len(expected)
        assert all(
            body.closed and body.volume_mm3 == pytest.approx(64) for body in bodies
        )
        assert _centers(bodies) == expected
        for name, z, *_ in rows:
            (original,) = [body for body in bodies if body.name == name]
            assert _centers((original,)) == {(30, 0, z)}
        forge.save(output / "model.sc")


@pytest.mark.verifies("VER-SOLPAT-PATH-ORIENTATION", id="TEST-SOLPAT-PATH-ORIENTATION")
def test_asymmetric_path_orientation(native_case, forge_session, native_query):
    """Given: A non-square seed with an off-center through-hole and a turned path.
    When: Pattern, save, reopen and change the pitch to reach the second segment.
    Then: Every copy keeps its exact signed bore offset, bounds and center.
    """
    pitch = Parameter("pitch_mm", 30)
    with Sketch("Path") as path:
        Polygon2D([(0, 0), (120, 0), (120, 60), (0, 60)])
    seed = Box(10, 6, 4, name="Seed")
    drilled = seed + Hole(d=2).on(seed.top, x=2, y=1)
    model = drilled.path_pattern(path=path, count=4, spacing=pitch)
    output, command = native_case("asymmetric_path_orientation")
    with forge_session(output, command) as (forge, backend):
        forge.execute(ModelIR((model.to_ir(),)))
        _verify_asymmetric_path(
            forge,
            backend,
            native_query,
            {(0, 0, 0), (30, 0, 0), (60, 0, 0), (90, 0, 0)},
        )
        forge.save(output / "model.sc")
    with forge_session(output, command, "reopen-session.json") as (fresh, reopened):
        native_query(reopened, "doc.open", {"path": str(output / "model.sc")})
        changed = native_query(
            reopened, "parameters.change", {"name": "pitch_mm", "expression": 50}
        )
        assert changed["errors"] == []
        _verify_asymmetric_path(
            fresh,
            reopened,
            native_query,
            {(0, 0, 0), (50, 0, 0), (100, 0, 0), (120, 30, 0)},
        )
        fresh.save(output / "edited.sc")


def _verify_asymmetric_path(forge, backend, query, expected):
    bodies = forge.measure()
    assert len(bodies) == len(expected)
    assert _centers(bodies) == expected
    for body in bodies:
        assert body.closed
        assert body.volume_mm3 == pytest.approx(240 - 4 * math.pi)
        ((x, y, z),) = _centers((body,))
        assert body.minimum == pytest.approx((x - 5, y - 3, z - 2), abs=1e-6)
        assert body.maximum == pytest.approx((x + 5, y + 3, z + 2), abs=1e-6)
        faces = query(backend, "model.faces", {"body": body.name})["faces"]
        (cylinder,) = [
            face["cylinder"]
            for face in faces
            if face.get("cylinder") and face["cylinder"]["radius"] == pytest.approx(1)
        ]
        assert cylinder["origin"][:2] == pytest.approx((x + 2, y + 1), abs=1e-6)
        assert abs(cylinder["axis"][2]) == pytest.approx(1)


def _verify(bodies, kind, count):
    assert all(body.closed for body in bodies)
    if kind == "feature":
        assert len(bodies) == 1
        assert bodies[0].volume_mm3 == pytest.approx(
            200 * 80 * 10 - count * math.pi * 16 * 10
        )
    else:
        assert len(bodies) == count * (2 if kind == "rectangular" else 1)
        assert all(body.volume_mm3 == pytest.approx(240) for body in bodies)
        centers = _centers(bodies)
        if kind == "linear":
            assert centers == {(i * 30, 0, 0) for i in range(count)}
        elif kind == "rectangular":
            assert centers == {
                (i * 30, j * 20, 0) for i in range(count) for j in range(2)
            }
        elif kind == "circular":
            assert all(math.hypot(x, y) == pytest.approx(30) for x, y, _ in centers)
            # Full circle: independently expected evenly spaced angular positions.
            assert centers == {
                (
                    round(30 * math.cos(2 * math.pi * i / count), 6),
                    round(30 * math.sin(2 * math.pi * i / count), 6),
                    0,
                )
                for i in range(count)
            }
        elif kind == "path":
            # The 10 x 6 x 4 seed must not turn with the path tangent.
            for body in bodies:
                dimensions = tuple(
                    hi - lo for lo, hi in zip(body.minimum, body.maximum)
                )
                assert dimensions == pytest.approx((10, 6, 4), abs=1e-6)


def _centers(bodies):
    return {
        tuple(round((lo + hi) / 2, 6) for lo, hi in zip(b.minimum, b.maximum))
        for b in bodies
    }


def _assert_hole_centers(backend, native_query, body, count):
    faces = native_query(backend, "model.faces", {"body": body})["faces"]
    actual = {
        tuple(round(value, 6) for value in face["cylinder"]["origin"][:2])
        for face in faces
        if face.get("cylinder") and face["cylinder"]["radius"] == pytest.approx(4)
    }
    assert actual == {(-60 + i * 30, 0) for i in range(count)}
