"""Public finite extrusion extent and source intent without a CAD runtime."""

import pytest

from forge import Circle2D, Direction, ForgeError, Rectangle2D, Sketch
from forge.ir.extrude import ExtrudeIR
from forge.ir.sketch import Boolean2DIR, Rectangle2DIR


@pytest.mark.parametrize(
    ("distance", "direction", "bounds"),
    [
        (40, None, (0, 40)),
        (-40, None, (-40, 0)),
        (40, Direction.NEGATIVE, (-40, 0)),
        (40, Direction.BOTH, (-20, 20)),
        ((-10, 30), None, (-10, 30)),
    ],
)
@pytest.mark.verifies("VER-EXTRUDE-EXTENT", id="TEST-EXTRUDE-EXTENT")
def test_extent_intent(distance, direction, bounds) -> None:
    """Given: Five independent rectangle extents including signed and asymmetric bounds.
    When: Author each finite extrusion.
    Then: The neutral source and exact signed bounds match the independent values.
    """
    result = Rectangle2D(60, 40).extrude(distance, dir=direction).to_ir()
    assert isinstance(result.geometry, ExtrudeIR)
    assert result.geometry.bounds() == bounds
    assert result.geometry.source == Rectangle2DIR(60, 40)


@pytest.mark.verifies("VER-EXTRUDE-SOURCE", id="TEST-EXTRUDE-SOURCE")
def test_preserve_source_and_symmetry() -> None:
    """Given: A rectangle minus a circle.
    When: Extrude by symmetric bounds and by total thickness.
    Then: Both bounds agree, intents remain distinct and the exact Boolean source survives.
    """
    profile = Rectangle2D(60, 40) - Circle2D(d=20)
    a = profile.extrude((-20, 20)).to_ir().geometry
    b = profile.extrude(40, dir=Direction.BOTH).to_ir().geometry
    assert isinstance(a, ExtrudeIR) and isinstance(b, ExtrudeIR)
    assert a.bounds() == b.bounds()
    assert a != b
    assert isinstance(a.source, Boolean2DIR)
    assert a.source is profile.to_ir()


@pytest.mark.verifies("VER-EXTRUDE-SKETCH", id="TEST-EXTRUDE-SKETCH")
def test_explicit_sketch() -> None:
    """Given: A named sketch containing a rectangle and circle.
    When: Extrude the completed sketch.
    Then: The exact sketch identity is the neutral extrusion source.
    """
    with Sketch("Plate") as sketch:
        Rectangle2D(60, 40)
        Circle2D(d=20)
    geometry = sketch.extrude(40).to_ir().geometry
    assert isinstance(geometry, ExtrudeIR)
    assert geometry.source is sketch.to_ir()


@pytest.mark.parametrize(
    ("distance", "direction"),
    [
        (0, None),
        (True, None),
        (float("nan"), None),
        ((20, -20), None),
        ((10, 20), None),
        ((-20, 20), Direction.BOTH),
        (-40, Direction.NEGATIVE),
    ],
)
@pytest.mark.verifies("VER-EXTRUDE-INVALID", id="TEST-EXTRUDE-INVALID")
def test_invalid_extent(distance, direction) -> None:
    """Given: Seven invalid signed, directional or interval extent combinations.
    When: Request a finite circle extrusion.
    Then: Each fails with the expected nonzero extent diagnostic.
    """
    with pytest.raises(ForgeError, match="Expected nonzero"):
        Circle2D(d=20).extrude(distance, dir=direction)
