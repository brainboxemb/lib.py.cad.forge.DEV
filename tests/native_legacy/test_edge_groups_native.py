"""Native tests of public edge selectors, independent of raw topology probes."""

import json
import math
from itertools import combinations

import pytest
from test_parameters_native import _query, _runtime

from forge import Anchor, Axis, Box, Cylinder, Edges, Parameter, Vector
from forge.backend.solidcraft import SolidCraftBackend
from forge.backend.solidcraft.commands.edge_modifier import EdgeModifierCommand
from forge.forge import Forge
from forge.ir.model import ModelIR

_CARDINALS = (
    Anchor.LEFT,
    Anchor.RIGHT,
    Anchor.FRONT,
    Anchor.BACK,
    Anchor.TOP,
    Anchor.BOTTOM,
)
_PAIRS = [
    a + b
    for a, b in combinations(_CARDINALS, 2)
    if sum(x * y for x, y in zip(a.vector, b.vector)) == 0
]


@pytest.mark.parametrize("pair", _PAIRS)
@pytest.mark.verifies("VER-EDMOD-NATIVE-ALL-PAIRS", id="TEST-EDMOD-NATIVE-ALL-PAIRS")
def test_public_cardinal_pair(pair):
    output, command = _runtime("fillet_pair_" + pair.value)
    forge = Forge()
    backend = SolidCraftBackend(command, workspace=output)
    forge.configure_backend(backend)
    model = Box(80, 50, 15).fillet(1, edges=pair)
    with forge:
        forge.execute(ModelIR((model.to_ir(),)))
        (body,) = forge.measure()
        length = (80, 50, 15)[pair.vector.index(0)]
        assert body.closed
        assert body.volume_mm3 == pytest.approx(
            80 * 50 * 15 - length * (1 - math.pi / 4)
        )
        _assert_picks(backend, 1)
        forge.save(output / "model.sc")
    (output / "session.json").write_text(json.dumps(backend.trace, indent=2))


@pytest.mark.parametrize(
    "case,selector,expected",
    [
        ("vertical", Edges.VERTICAL, 4),
        ("horizontal", Edges.HORIZONTAL, 8),
        ("all", Edges.ALL, 12),
        ("parallel_x", Edges.parallel(Axis.X), 4),
        ("rotated", Edges.VERTICAL, 4),
        ("diagonal", Edges.parallel(Vector(1, 1, 0)), 4),
        ("cylinder", Edges.HORIZONTAL, 2),
        ("drilled", Edges.HORIZONTAL, 10),
    ],
)
@pytest.mark.verifies("VER-EDMOD-NATIVE-GROUPS", id="TEST-EDMOD-NATIVE-GROUPS")
def test_public_edge_groups(case, selector, expected):
    output, command = _runtime("fillet_group_" + case)
    forge = Forge()
    backend = SolidCraftBackend(command, workspace=output)
    forge.configure_backend(backend)
    seed = Box(80, 50, 15)
    volume = 80 * 50 * 15
    if case == "rotated":
        seed = seed.rotate(Axis.X, 90)
    elif case == "diagonal":
        seed = seed.rotate(Axis.Z, 45)
    elif case == "cylinder":
        seed = Cylinder(d=20, h=15)
        volume = math.pi * 100 * 15
    elif case == "drilled":
        seed = seed - Cylinder(d=12, h=30)
        volume -= math.pi * 36 * 15
    model = seed.fillet(1, edges=selector)
    with forge:
        forge.execute(ModelIR((model.to_ir(),)))
        (body,) = forge.measure()
        assert body.closed and 0 < body.volume_mm3 < volume
        _assert_picks(backend, expected)
        if case in ("vertical", "parallel_x", "rotated", "diagonal"):
            length = {"vertical": 15, "parallel_x": 80, "rotated": 50, "diagonal": 80}[
                case
            ]
            assert body.volume_mm3 == pytest.approx(
                volume - 4 * length * (1 - math.pi / 4)
            )
        forge.save(output / "model.sc")
        forge.screenshot(output / "preview.png")
    (output / "session.json").write_text(json.dumps(backend.trace, indent=2))


@pytest.mark.verifies(
    "VER-EDMOD-NATIVE-SOURCE-EDIT", id="TEST-EDMOD-NATIVE-SOURCE-EDIT"
)
def test_edge_binding_survives_upstream_dimension_edit():
    output, command = _runtime("fillet_pair_source_edit")
    forge = Forge()
    backend = SolidCraftBackend(command, workspace=output)
    forge.configure_backend(backend)
    height = Parameter("height_mm", 15)
    model = Box(80, 50, height).fillet(1, edges=Anchor.FRONT + Anchor.LEFT)
    with forge:
        forge.execute(ModelIR((model.to_ir(),)))
        _assert_picks(backend, 1)
        forge.save(output / "model.sc")
    fresh = Forge()
    reopened = SolidCraftBackend(command, workspace=output)
    fresh.configure_backend(reopened)
    with fresh:
        _query(reopened, "doc.open", {"path": str(output / "model.sc")})
        for height_mm in (25, 10):
            changed = _query(
                reopened,
                "parameters.change",
                {
                    "name": "height_mm",
                    "expression": height_mm,
                },
            )
            assert changed["errors"] == []
            (body,) = fresh.measure()
            assert body.closed
            assert body.volume_mm3 == pytest.approx(
                height_mm * (80 * 50 - (1 - math.pi / 4))
            )
        fresh.save(output / "edited.sc")
    (output / "session.json").write_text(json.dumps(backend.trace, indent=2))
    (output / "reopen-session.json").write_text(json.dumps(reopened.trace, indent=2))


def _assert_picks(backend, count):
    (modifier,) = [
        c for c in backend.last_commands if isinstance(c, EdgeModifierCommand)
    ]
    assert len(modifier.references) == count
    assert len(set(modifier.references)) == count
