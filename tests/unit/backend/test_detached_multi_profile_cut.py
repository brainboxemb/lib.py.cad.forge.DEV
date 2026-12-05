"""Plan detached multi-profile cuts at the neutral backend boundary."""

from dataclasses import replace

import pytest

from forge.backend.solidcraft.commands.combine import CombineCommand
from forge.backend.solidcraft.commands.extrude import ExtrudeCommand
from forge.backend.solidcraft.translators.shape import ShapeTranslator
from forge.backend.solidcraft.translators.sketch import SketchTranslator
from forge.ir import (
    BodyCopyIR,
    BooleanIR,
    BoxIR,
    ExtrudeIR,
    ModelIR,
    Rectangle2DIR,
    ShapeIR,
    SketchIR,
)
from forge.ir.parameter import ParameterIR
from forge.ir.profile_selection import PointProfileSelectionIR
from forge.ir.scalar import LiteralIR
from forge.shared.geometry import Anchor, Direction, Plane


@pytest.mark.verifies("VER-EXTRUDE-DETACHED-PLAN", id="TEST-EXTRUDE-DETACHED-PLAN")
@pytest.mark.parametrize("select_points", [False, True], ids=["default", "points"])
def test_detached_multi_profile_cut_targets_receiver(select_points):
    """Given: A plate and a detached sketch with two separate closed regions.
    When: Plan a finite symbolic cut and bind the actual sketch/body handles.
    Then: One native cut preserves both selections and dimensional dependencies.
    """
    height = ParameterIR("height_mm", LiteralIR(10), "mm")
    depth = ParameterIR("depth_mm", LiteralIR(3), "mm")
    plate = ShapeIR(BoxIR(40, 30, height), anchor=Anchor.BOTTOM, name="Plate")
    sketch = SketchIR(
        "Recesses",
        Plane.XY,
        (Rectangle2DIR(6, 4, (-10, 0)), Rectangle2DIR(8, 3, (10, 0))),
        offset=height,
    )
    points = ((-10, 0), (10, 0))
    selection = PointProfileSelectionIR(points) if select_points else None
    tool = ShapeIR(ExtrudeIR(sketch, depth, Direction.NEGATIVE, profiles=selection))
    model = ModelIR((ShapeIR(BooleanIR(plate, tool, "cut"), name="Plate"),))

    plan, roots = ShapeTranslator().plan_model(model)

    assert roots == (1,)
    assert len(plan) == 2
    assert plan[0].target is None
    cut = plan[1]
    assert cut.target == 0 and cut.tool is None
    assert cut.extrusion is not None
    assert cut.extrusion.sketch is sketch and cut.extrusion.datum is None
    assert isinstance(cut.command, ExtrudeCommand)
    bound = cut.command.bind("ObservedPlate", None).bind_sketch(17, ())
    expected = {
        "sketch": 17,
        "direction": "negative",
        "operation": "cut",
        "distance": "depth_mm",
        "targets": ["ObservedPlate"],
    }
    if select_points:
        expected["profiles"] = [{"point": [-10, 0]}, {"point": [10, 0]}]
    assert bound.to_dict() == {"command": "solid.extrude", "params": expected}
    create = SketchTranslator().translate(sketch)[0].to_dict()
    assert create["params"]["plane"]["origin"] == [0, 0, "height_mm"]
    assert {parameter.name for parameter in model.parameters} == {
        "height_mm",
        "depth_mm",
    }


@pytest.mark.verifies("VER-EXTRUDE-DETACHED-PLAN", id="TEST-EXTRUDE-DETACHED-CONTROLS")
@pytest.mark.parametrize(
    "case", ["standalone", "single", "named", "shifted", "copied", "join", "intersect"]
)
def test_detached_cut_preserves_other_tool_histories(case):
    """Given: A standalone or intentionally independent extrusion operand.
    When: Plan the existing single-body or non-cut history.
    Then: It retains new-body extrusion and explicit combine where applicable.
    """
    plate = ShapeIR(BoxIR(40, 30, 10), name="Plate")
    entities = (Rectangle2DIR(6, 4, (-10, 0)), Rectangle2DIR(8, 3, (10, 0)))
    if case == "single":
        entities = entities[:1]
    sketch = SketchIR("Recesses", Plane.XY, entities)
    tool = ShapeIR(ExtrudeIR(sketch, 3))
    if case == "named":
        tool = replace(tool, name="Tool")
    if case == "shifted":
        tool = replace(tool, position=(1, 0, 0))
    if case == "standalone":
        model = ModelIR((tool,))
    else:
        operation = case if case in {"join", "intersect"} else "cut"
        result = ShapeIR(BooleanIR(plate, tool, operation), name="Plate")
        objects = (result,)
        if case == "copied":
            objects += (ShapeIR(BodyCopyIR(tool), name="Copy"),)
        model = ModelIR(objects)

    plan = ShapeTranslator().translate(model)

    (extrusion,) = [
        step.command for step in plan if isinstance(step.command, ExtrudeCommand)
    ]
    assert extrusion.operation == "new"
    combines = [
        step.command for step in plan if isinstance(step.command, CombineCommand)
    ]
    if case == "standalone":
        assert not combines
    else:
        (combine,) = combines
        assert combine.operation == operation
