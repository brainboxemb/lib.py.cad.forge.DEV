"""Native tangent chain comparison on a concave CornerBracket profile."""

import json
import math

import pytest
from test_parameters_native import _query, _runtime

from forge import Direction, Edges, Parameter, Polygon2D
from forge.backend.solidcraft import SolidCraftBackend
from forge.backend.solidcraft.commands.edge_modifier import EdgeModifierCommand
from forge.forge import Forge
from forge.ir.model import ModelIR


@pytest.mark.parametrize("kind", ["chamfer", "fillet"])
@pytest.mark.verifies("VER-EDMOD-NATIVE-TANGENT", id="TEST-EDMOD-NATIVE-TANGENT")
def test_tangent_chain_corner_bracket(kind):
    output, command = _runtime("tangent_chain_" + kind)
    volumes = {}
    for chain in (False, True):
        depth = Parameter("depth_mm", 24)
        profile = Polygon2D(
            [
                ("outer", (0, 0)),
                ("tip", (60, 0)),
                ("inner_horizontal", (60, 12)),
                ("inner_vertical", (12, 12)),
                ("v_tip", (12, 60)),
                ("back", (0, 60)),
            ]
        )
        body = profile.extrude(depth, dir=Direction.BOTH)
        body = body.fillet(4, edges=Edges.from_vertices("inner_vertical"))
        model = getattr(body, kind)(
            0.6,
            edges=Edges.from_profile("inner_horizontal"),
            tangent_chain=chain,
        )
        forge = Forge()
        backend = SolidCraftBackend(command, workspace=output)
        forge.configure_backend(backend)
        design = output / f"model_{chain}.sc"
        with forge:
            try:
                forge.execute(ModelIR((model.to_ir(),)))
                modifiers = [
                    c
                    for c in backend.last_commands
                    if isinstance(c, EdgeModifierCommand)
                ]
                assert len(modifiers) == 2
                assert len(modifiers[-1].references) == 2
                assert modifiers[-1].to_dict()["params"]["tangent_chain"] is chain
                (actual,) = forge.measure()
                assert actual.closed
                assert actual.minimum == pytest.approx((0, 0, -12))
                assert actual.maximum == pytest.approx((60, 60, 12))
                volumes[chain] = actual.volume_mm3
                forge.save(design)
                faces = _query(backend, "model.faces", {"body": actual.name})
                (output / f"faces_{chain}.json").write_text(json.dumps(faces, indent=2))
            finally:
                (output / f"session_{chain}.json").write_text(
                    json.dumps(backend.trace, indent=2)
                )
        fresh = Forge()
        reopened = SolidCraftBackend(command, workspace=output)
        fresh.configure_backend(reopened)
        with fresh:
            try:
                _query(reopened, "doc.open", {"path": str(design.resolve())})
                changed = _query(
                    reopened,
                    "parameters.change",
                    {"name": "depth_mm", "expression": 30},
                )
                assert changed["errors"] == []
                (edited,) = fresh.measure()
                assert edited.closed
                area = 1296 + 16 - 4 * math.pi
                assert edited.volume_mm3 - actual.volume_mm3 == pytest.approx(area * 6)
                fresh.save(output / f"edited_{chain}.sc")
            finally:
                (output / f"reopen_{chain}.json").write_text(
                    json.dumps(reopened.trace, indent=2)
                )
    assert volumes[True] < volumes[False]
