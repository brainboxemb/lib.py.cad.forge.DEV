"""F0 diagnostic only: native feature repetition before generic Forge support."""

import math

import pytest

from forge.ir.extrude import ExtrudeIR
from forge.ir.model import ModelIR
from forge.ir.parameter import ParameterIR
from forge.ir.primitives3d import BoxIR, CylinderIR
from forge.ir.primitives3d.plastic import BossIR, PlasticIR
from forge.ir.scalar import LiteralIR
from forge.ir.shape import BooleanIR, EdgeModifierIR, Face, ShapeIR, ShellIR
from forge.ir.sketch import Rectangle2DIR, SketchIR
from forge.shared.geometry import Anchor, Edges, Faces


@pytest.mark.parametrize("kind", ["cylinder", "extrude", "boss"])
def test_native_applied_pattern_feasibility(
    kind, native_case, native_session, native_query
):
    """Given: A single natively applied seed on a live receiving body.
    When: Pattern its observed native feature, save, reopen and edit dimensions.
    Then: Four stations remain on one receiver and regenerate independently.
    """
    output, command = native_case(f"m1_feasibility_{kind}")
    body_name = "Tray" if kind == "boss" else "Plate"
    seed_command = {
        "cylinder": "solid.cylinder",
        "extrude": "solid.extrude",
        "boss": "plastic.boss",
    }[kind]
    px, py = (58, 49) if kind == "boss" else (40, 20)
    with native_session(output, command) as backend:
        result = backend.execute(ModelIR((_seed(kind),)))
        assert result.created_bodies == (body_name,)
        commands = [item.to_dict() for item in backend.last_commands]
        (seed,) = [item for item in commands if item["command"] == seed_command]
        if kind != "boss":
            assert seed["params"]["operation"] == "join"
            assert seed["params"]["targets"] == [body_name]
        else:
            assert seed["params"]["body"] == body_name
        feature = _observed_feature(backend, seed_command)
        observed = native_query(backend, "timeline.inspect", {"feature": feature})
        assert isinstance(observed["name"], str) and observed["name"]
        for name, value in (("pitch_x_mm", px), ("pitch_y_mm", py)):
            native_query(
                backend,
                "parameters.add",
                {"name": name, "expression": value, "unit": "mm"},
            )
        pattern = native_query(
            backend,
            "solid.pattern.rectangular",
            {
                "features": [observed["name"]],
                "count1": 2,
                "spacing1": "pitch_x_mm",
                "dir1": [1, 0, 0],
                "alignment": "right",
                "reversed": False,
                "count2": 2,
                "spacing2": "pitch_y_mm",
                "dir2": [0, 1, 0],
                "alignment2": "right",
                "reversed2": False,
            },
        )
        assert pattern["created_bodies"] == []
        assert pattern["removed_bodies"] == []
        assert pattern["bodies"] == [body_name]
        assert type(pattern["feature"]) is int
        _verify(backend, native_query, kind, 2, 4, px, py)
        backend.save(output / "model.sc")
    with native_session(output, command, "reopen-session.json") as backend:
        native_query(backend, "doc.open", {"path": str(output / "model.sc")})
        _verify(backend, native_query, kind, 2, 4, px, py)
        edits = [
            ("height_mm", 5, 2, 5, px, py),
            ("pitch_x_mm", px - 2, 2, 5, px - 2, py),
            ("pitch_y_mm", py - 2, 2, 5, px - 2, py - 2),
        ]
        if kind == "boss":
            edits.extend(
                [
                    ("wall_mm", 3, 3, 5, px - 2, py - 2),
                    ("wall_mm", 2, 2, 5, px - 2, py - 2),
                ]
            )
        edits.extend(
            [
                ("height_mm", 4, 2, 4, px - 2, py - 2),
                ("pitch_x_mm", px, 2, 4, px, py - 2),
                ("pitch_y_mm", py, 2, 4, px, py),
            ]
        )
        for name, value, wall, height, pitch_x, pitch_y in edits:
            change = native_query(
                backend, "parameters.change", {"name": name, "expression": value}
            )
            assert change["errors"] == [], (name, change)
            _verify(backend, native_query, kind, wall, height, pitch_x, pitch_y)
        backend.save(output / "restored.sc")


def _seed(kind):
    height = ParameterIR("height_mm", LiteralIR(4), "mm")
    if kind == "boss":
        tray = ShapeIR(BoxIR(95, 66, 24), anchor=Anchor.BOTTOM, name="Tray")
        rounded = ShapeIR(EdgeModifierIR(tray, 5, Edges.VERTICAL), name="Tray")
        wall = ParameterIR("wall_mm", LiteralIR(2), "mm")
        shell = ShapeIR(ShellIR(rounded, wall, (Faces.TOP,)), name="Tray")
        return ShapeIR(
            PlasticIR(
                shell,
                BossIR(6, height, 2.5),
                (-39, -24.5, 0),
                Face(shell, Faces.INNER_BOTTOM),
            ),
            name="Tray",
        )
    plate = ShapeIR(BoxIR(100, 60, 2), anchor=Anchor.BOTTOM, name="Plate")
    if kind == "cylinder":
        seed = ShapeIR(
            CylinderIR(6, height), position=(-20, -10, 2), anchor=Anchor.BOTTOM
        )
    else:
        sketch = SketchIR(
            "Seed", Face(plate, Faces.TOP), (Rectangle2DIR(6, 4, (-20, -10)),)
        )
        seed = ShapeIR(ExtrudeIR(sketch, height))
    return ShapeIR(BooleanIR(plate, seed), name="Plate")


def _observed_feature(backend, command):
    (request,) = [
        row["request"]
        for row in backend.trace
        if row.get("request", {}).get("params", {}).get("arguments", {}).get("command")
        == command
    ]
    (response,) = [
        row["response"]
        for row in backend.trace
        if row.get("response", {}).get("id") == request["id"]
    ]
    feature = backend._payload(response["result"])["feature"]
    assert type(feature) is int and feature >= 0
    return feature


def _verify(backend, query, kind, wall, height, px, py):
    (body,) = backend.measure()
    assert body.closed
    if kind == "boss":
        assert body.name == "Tray"
        assert body.minimum == pytest.approx((-47.5, -33, 0))
        assert body.maximum == pytest.approx((47.5, 33, 24))
        outer = 95 * 66 - (4 - math.pi) * 25
        inner = (95 - 2 * wall) * (66 - 2 * wall) - (4 - math.pi) * (5 - wall) ** 2
        expected = 24 * outer - (24 - wall) * inner
        expected += 4 * math.pi * (9 - 1.25**2) * height
        x0, y0 = -39, -24.5
        points = [
            (x0 + i * px + offset, y0 + j * py)
            for i in range(2)
            for j in range(2)
            for offset in (0, 2)
        ]
        heights = [wall, wall + height] * 4
    else:
        assert body.name == "Plate"
        assert body.minimum == pytest.approx((-50, -30, 0))
        assert body.maximum == pytest.approx((50, 30, 2 + height))
        area = math.pi * 9 if kind == "cylinder" else 24
        expected = 12000 + 4 * area * height
        x0, y0 = -20, -10
        points = [
            (x0 + i * px + offset, y0 + j * py)
            for i in range(2)
            for j in range(2)
            for offset in (0, 4)
        ]
        heights = [2 + height, 2] * 4
    assert body.volume_mm3 == pytest.approx(expected, abs=1e-4, rel=0)
    hits = query(
        backend,
        "view.pick",
        {
            "bodies": [body.name],
            "clouds": False,
            "rays": [{"origin": [x, y, 34], "dir": [0, 0, -1]} for x, y in points],
        },
    )["hits"]
    assert len(hits) == 8
    assert [hit["point"][2] for hit in hits] == pytest.approx(heights)
    if kind != "extrude":
        faces = query(backend, "model.faces", {"body": body.name})["faces"]
        centers = {
            tuple(round(v, 6) for v in face["cylinder"]["origin"][:2])
            for face in faces
            if face.get("cylinder") and face["cylinder"]["radius"] == pytest.approx(3)
        }
        assert centers == {
            (x0 + i * px, y0 + j * py) for i in range(2) for j in range(2)
        }
