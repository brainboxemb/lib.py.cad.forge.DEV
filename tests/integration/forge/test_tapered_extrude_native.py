"""Native single-sided tapered extrusion proof (#450)."""

import math

import pytest

from forge import Parameter, Rectangle2D
from forge.ir import ModelIR


@pytest.mark.verifies("VER-EXTRUDE-TAPER-NATIVE", id="TEST-EXTRUDE-TAPER-NATIVE")
def test_tapered_rectangle_saved_edits(native_case, forge_session, native_query):
    """Given: A non-square rectangle, height and negative taper.
    When: Extrude once and independently edit native height and draft.
    Then: The far-end area, bounds and integrated volume remain associative.
    """
    height = Parameter("height_mm", 20)
    draft = Parameter("draft_deg", -5)
    shape = Rectangle2D(60, 40).extrude(height, taper_deg=draft, name="Draft")
    output, command = native_case("tapered_rectangle")
    design = output / "model.sc"

    with forge_session(output, command) as (forge, backend):
        result = forge.execute(ModelIR((shape.to_ir(),)))
        assert result.created_bodies == ("Draft",)
        (extrusion,) = [
            item.to_dict()
            for item in backend.last_commands
            if item.to_dict()["command"] == "solid.extrude"
        ]
        assert extrusion["params"]["taper"] == "draft_deg"
        assert extrusion["params"]["distance"] == "height_mm"
        _verify(forge, backend, native_query, 20, -5)
        forge.save(design)

    with forge_session(output, command, "reopen-session.json") as (fresh, backend):
        native_query(backend, "doc.open", {"path": str(design)})
        _verify(fresh, backend, native_query, 20, -5)
        for name, value, h, angle in (
            ("draft_deg", 5, 20, 5),
            ("height_mm", 24, 24, 5),
            ("draft_deg", -5, 24, -5),
            ("height_mm", 20, 20, -5),
        ):
            edit = native_query(
                backend, "parameters.change", {"name": name, "expression": value}
            )
            assert edit["errors"] == []
            _verify(fresh, backend, native_query, h, angle)


def _verify(forge, backend, query, height, angle):
    (body,) = forge.measure()
    assert body.name == "Draft" and body.closed
    delta = height * math.tan(math.radians(angle))
    growth = max(0, delta)
    volume = height * (2400 + 100 * delta + 4 * delta**2 / 3)
    assert body.minimum == pytest.approx((-30 - growth, -20 - growth, 0), abs=1e-5)
    assert body.maximum == pytest.approx((30 + growth, 20 + growth, height), abs=1e-5)
    assert body.volume_mm3 == pytest.approx(volume, rel=1e-7)
    faces = query(backend, "model.faces", {"body": body.name})["faces"]
    (top,) = [
        face
        for face in faces
        if face.get("plane_normal") is not None
        and face["plane_normal"][2] == pytest.approx(1)
        and face["point"][2] == pytest.approx(height)
    ]
    assert top["area_mm2"] == pytest.approx(
        (60 + 2 * delta) * (40 + 2 * delta), rel=1e-7
    )
