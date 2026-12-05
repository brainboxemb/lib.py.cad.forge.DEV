"""Public construction-frame support and operation boundaries."""

import pytest

from forge import Axis, Box, Faces, ForgeError, Loft, Polygon2D, Sketch


@pytest.mark.parametrize("target", ["face", "reference", "revolve", "loft", "path"])
@pytest.mark.parametrize(
    "frame_kwargs",
    [{"origin": (0, 0, 2)}, {"rotation": (15, 25, 35)}],
    ids=["origin", "rotation"],
)
@pytest.mark.verifies("VER-FRAME-SUPPORT-LIMITS", id="TEST-FRAME-SUPPORT-LIMITS")
def test_explicit_frame_support_limits(target, frame_kwargs):
    """Given: A valid support or operation and explicit origin or rotation.
    When: Request a construction frame outside its supported scope.
    Then: Reject that combination with the established public diagnostic.
    """
    if target in {"face", "reference"}:
        body = Box(20, 20, 10)
        support = body.face(Faces.TOP) if target == "face" else body.top
        Sketch(plane=support)
        with pytest.raises(ForgeError) as caught:
            Sketch(plane=support, **frame_kwargs)
        assert caught.value.code == "INVALID_SKETCH"
        return

    points = [(5, 2), (15, 2), (15, 6), (5, 6)]
    with Sketch("Control") as control:
        Polygon2D(points)
    with Sketch("Explicit", **frame_kwargs) as explicit:
        Polygon2D(points)

    if target == "revolve":
        control.revolve(axis=Axis.X)
        with pytest.raises(ForgeError) as caught:
            explicit.revolve(axis=Axis.X)
        assert caught.value.code == "INVALID_REVOLVE"
    elif target == "loft":
        with Sketch("Control tip", offset=12) as control_tip:
            Polygon2D(points)
        Loft([control, control_tip])
        with Sketch("Explicit tip", offset=12) as explicit_tip:
            Polygon2D(points)
        with pytest.raises(ForgeError) as caught:
            Loft([explicit, explicit_tip])
        assert caught.value.code == "INVALID_LOFT"
    else:
        Box(2, 2, 2).path_pattern(path=control, count=2, spacing=3)
        with pytest.raises(ForgeError) as caught:
            Box(2, 2, 2).path_pattern(path=explicit, count=2, spacing=3)
        assert caught.value.code == "INVALID_SHAPE_PATTERN"
