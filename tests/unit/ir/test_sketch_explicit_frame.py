"""Neutral construction-plane rotation without frontend or CAD dependencies."""

import pytest

from forge.ir.sketch import SketchIR
from forge.shared.geometry.plane import Plane

# Independent columns of Rz(60) * Ry(45) * Rx(30), calculated from the
# standard right-handed axis rotations, not the implementation helper.
_X = (0.3535533905932738, 0.6123724356957945, -0.7071067811865476)
_Y = (-0.5732233047033631, 0.7391989197401165, 0.3535533905932738)
_Z = (0.7391989197401165, 0.2803300858899106, 0.6123724356957945)
_NEG_Y = (0.5732233047033631, -0.7391989197401165, -0.3535533905932738)


@pytest.mark.parametrize(
    ("plane", "expected"),
    [
        (Plane.XY, (_X, _Y, _Z)),
        (Plane.XZ, (_X, _Z, _NEG_Y)),
        (Plane.YZ, (_Y, _Z, _X)),
    ],
    ids=["xy", "xz", "yz"],
)
@pytest.mark.verifies("VER-FRAME-EULER-ORDER", id="TEST-FRAME-EULER-ORDER")
def test_explicit_frame_euler_order(plane, expected):
    """Given: A principal plane and three noncommuting fixed angles.
    When: Resolve the neutral sketch basis in owner coordinates.
    Then: Every axis matches an independent X-then-Y-then-Z rotation.
    """
    sketch = SketchIR("Tilted", plane, (), rotation=(30, 45, 60))
    frame = sketch.standard_basis()
    assert frame.x == pytest.approx(expected[0], abs=1e-12, rel=0)
    assert frame.y == pytest.approx(expected[1], abs=1e-12, rel=0)
    assert frame.z == pytest.approx(expected[2], abs=1e-12, rel=0)
