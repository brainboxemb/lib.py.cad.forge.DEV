"""Taper intent and existing straight extrusion compatibility."""

import pytest

from forge import Circle2D, Direction, ForgeError, Parameter, Rectangle2D, Sketch
from forge.backend.solidcraft.translators.extrude import ExtrudeTranslator
from forge.ir import ModelIR
from forge.ir.extrude import ExtrudeIR


@pytest.mark.verifies("VER-EXTRUDE-TAPER-PLAN", id="TEST-EXTRUDE-TAPER-PLAN")
@pytest.mark.parametrize("explicit", [False, True])
def test_taper_angular_dependency(explicit):
    """Given: A rectangle and editable initial zero draft.
    When: Author via a profile or explicit sketch and plan the extrusion.
    Then: The angular expression survives; ordinary zero remains omitted.
    """
    angle = Parameter("draft_deg", 0)
    if explicit:
        with Sketch("Profile") as sketch:
            Rectangle2D(60, 40)
        shape = sketch.extrude(10, dir=Direction.NEGATIVE, taper_deg=angle)
    else:
        shape = Rectangle2D(60, 40).extrude(10, dir=Direction.NEGATIVE, taper_deg=angle)
    model = ModelIR((shape.to_ir(),))
    assert [(p.name, p.unit) for p in model.parameters] == [("draft_deg", "deg")]
    geometry = shape.to_ir().geometry
    assert isinstance(geometry, ExtrudeIR)
    assert geometry.to_dict()["taper_deg"] == angle.ir.to_dict()
    command = ExtrudeTranslator().translate(geometry).command.bind_sketch(1, ())
    assert command.to_dict()["params"]["taper"] == "draft_deg"
    assert command.direction == "negative"

    straight = Rectangle2D(60, 40).extrude(10).to_ir().geometry
    zero = Rectangle2D(60, 40).extrude(10, taper_deg=0).to_ir().geometry
    assert isinstance(straight, ExtrudeIR) and isinstance(zero, ExtrudeIR)
    assert straight.to_dict() == zero.to_dict()
    assert "taper_deg" not in straight.to_dict()
    assert (
        "taper"
        not in ExtrudeTranslator()
        .translate(zero)
        .command.bind_sketch(1, ())
        .to_dict()["params"]
    )


@pytest.mark.verifies("VER-EXTRUDE-TAPER-PLAN", id="TEST-EXTRUDE-TAPER-INVALID")
@pytest.mark.parametrize(
    ("distance", "direction", "angle"),
    [
        (10, None, 90),
        (10, None, -90),
        (10, None, True),
        (10, None, float("nan")),
        (10, Direction.BOTH, 5),
        ((-5, 5), None, 5),
    ],
)
def test_invalid_taper(distance, direction, angle):
    """Given: An invalid angle or unqualified extent.
    When: Author a tapered circle.
    Then: A structured diagnostic rejects it before CAD execution.
    """
    with pytest.raises(ForgeError, match="Expected finite taper"):
        Circle2D(d=20).extrude(distance, dir=direction, taper_deg=angle)


@pytest.mark.verifies("VER-EXTRUDE-TAPER-PLAN", id="TEST-EXTRUDE-TAPER-UNIT")
def test_taper_length_parameter_is_rejected():
    """Given: A length parameter used as a draft angle.
    When: Resolve the model parameter roles.
    Then: Unit validation rejects the mismatched dimension.
    """
    shape = Circle2D(d=20).extrude(10, taper_deg=Parameter("length_mm", 5))
    with pytest.raises(ForgeError, match="requires 'deg'"):
        ModelIR((shape.to_ir(),))
