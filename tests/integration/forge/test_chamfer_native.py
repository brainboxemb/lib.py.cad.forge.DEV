"""Native equal and asymmetric chamfer qualification."""

import json
from dataclasses import asdict

import pytest

from forge import FRONT, LEFT, Axis, Box, Cylinder, Edges, Faces
from forge.backend.solidcraft.commands.edge_modifier import EdgeModifierCommand
from forge.ir.model import ModelIR


@pytest.mark.parametrize(
    "case, initial, edited, changes",
    [
        ("vertical", 59880, 59730, {"distance_mm": 3}),
        ("asymmetric", 59940, 59887.5, {"distance_mm": 3, "distance2_mm": 5}),
    ],
)
@pytest.mark.verifies(
    "VER-EDMOD-NATIVE-CHAMFER-EDIT", id="TEST-EDMOD-NATIVE-CHAMFER-EDIT"
)
def test_chamfer_native(
    case,
    initial,
    edited,
    changes,
    native_case,
    native_query,
    forge_session,
    snapshot_examples,
):
    """Given: A documented equal or asymmetric chamfer.
    When: Execute, save, reopen and edit the native distance parameters.
    Then: The same closed body retains the independently expected material volume.
    """
    name = f"chamfer_{case}"
    folder = snapshot_examples / name
    output, command = native_case(name)
    with forge_session(output, command) as (forge, backend):
        model = forge.load_file_model(folder / "model.py")
        assert model.to_dict() == json.loads((folder / "expected-ir.yml").read_text())
        result = forge.execute(model)
        (before,) = forge.measure()
        assert before.closed and before.volume_mm3 == pytest.approx(initial)
        forge.save(output / "model.sc")
        forge.screenshot(output / "preview.png")
    with forge_session(output, command, "reopen-session.json") as (fresh, reopened):
        native_query(reopened, "doc.open", {"path": str(output / "model.sc")})
        changed = native_query(reopened, "parameters.change", {"changes": changes})
        assert changed["errors"] == []
        (after,) = fresh.measure()
        assert after.closed and after.name == before.name
        assert after.volume_mm3 == pytest.approx(edited)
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
                "bodies": [asdict(before)],
                "edited": [asdict(after)],
            },
            indent=2,
        )
    )


@pytest.mark.parametrize(
    "case, selector, count",
    [
        ("horizontal", Edges.HORIZONTAL, 8),
        ("all", Edges.ALL, 12),
        ("parallel", Edges.parallel(Axis.Y), 4),
        ("pair", FRONT + LEFT, 1),
        ("top", Edges.from_faces(Faces.TOP), 4),
        ("cylinder", Edges.HORIZONTAL, 2),
        ("hole", [(6, 0, 7.5)], 1),
    ],
)
@pytest.mark.verifies(
    "VER-EDMOD-NATIVE-CHAMFER-SELECTION", id="TEST-EDMOD-NATIVE-CHAMFER-SELECTION"
)
def test_chamfer_uses_shared_selection(
    case, selector, count, native_case, forge_session
):
    """Given: A body and an exact edge selector of known cardinality.
    When: Execute the public chamfer through Forge.
    Then: The native command has the expected edge count and distance-only fields.
    """
    output, command = native_case("chamfer_selection_" + case)
    source = Box(80, 50, 15)
    if case == "cylinder":
        source = Cylinder(d=20, h=15)
    elif case == "hole":
        source = source - Cylinder(d=12, h=30)
    model = source.chamfer(1, edges=selector)
    with forge_session(output, command) as (forge, backend):
        forge.execute(ModelIR((model.to_ir(),)))
        (body,) = forge.measure()
        assert body.closed and body.volume_mm3 > 0
        (modifier,) = [
            cmd for cmd in backend.last_commands if isinstance(cmd, EdgeModifierCommand)
        ]
        payload = modifier.to_dict()
        assert payload["command"] == "solid.chamfer"
        assert len(payload["params"]["edges"]) == count
        assert payload["params"]["distance"] == 1
        assert "radius" not in payload["params"]
        assert "distance2" not in payload["params"]
        assert "flip" not in payload["params"]
        forge.save(output / "model.sc")
