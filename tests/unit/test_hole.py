"""Offline receiver, depth and native command binding contracts."""

import pytest

from forge import (
    Box,
    CounterboreHole,
    CountersinkHole,
    Edges,
    ForgeError,
    Hole,
    Parameter,
    ThreadedHole,
    Vector,
    feature,
)
from forge.backend.solidcraft.translators import ShapeTranslator
from forge.ir.model import ModelIR
from forge.ir.scalar import scalar_value


@pytest.mark.parametrize("depth", [None, 4])
@pytest.mark.verifies("VER-DRILL-PLAN", id="TEST-DRILL-PLAN")
def test_native_hole_plan(depth):
    body = Box(60, 40, 10, name="Plate")
    drilled = body + Hole(d=6, depth=depth, direction=Vector(0, 0, -2)).at(0, 0, 5)
    plan = ShapeTranslator().translate(ModelIR((drilled.to_ir(),)))
    assert len(plan) == 2
    params = {
        "position": [0, 0, 5],
        "direction": [0, 0, -1],
        "diameter": 6,
        "targets": ["Plate"],
    }
    if depth is not None:
        params["depth"] = 4
    assert plan[1].bind(["Plate"]).to_dict() == {
        "command": "solid.hole",
        "params": params,
    }
    assert drilled.name == "Plate"
    assert drilled.to_ir().geometry.source is body.to_ir()


@pytest.mark.verifies("VER-DRILL-PARAMETER", id="TEST-DRILL-PARAMETER")
def test_parameter_and_named_hole():
    body = Box(60, 40, 10)
    with feature("mount") as mount:
        drilled = body + Hole(d=Parameter("bore_mm", 6), direction=Vector(0, 0, -1)).at(
            0, 0, 5
        )
    patterned = drilled.linear_pattern(feature=mount, count=3, spacing=15)
    model = ModelIR((patterned.to_ir(),))
    plan = ShapeTranslator().translate(model)
    assert model.parameters[0].name == "bore_mm"
    assert plan[1].named_feature == "mount"
    assert plan[1].bind(["Plate"]).to_dict()["params"]["diameter"] == "bore_mm"


@pytest.mark.parametrize("d", [0, -1, True])
@pytest.mark.verifies("VER-DRILL-BAD-DIAMETER", id="TEST-DRILL-BAD-DIAMETER")
def test_invalid_hole_diameter(d):
    with pytest.raises(ForgeError):
        Hole(d=d)


@pytest.mark.verifies("VER-DRILL-PLACEMENT", id="TEST-DRILL-PLACEMENT")
def test_hole_requires_placement_but_direction_can_be_unresolved():
    with pytest.raises(ForgeError):
        Box(60, 40, 10) + Hole(d=6)
    plate = Box(60, 40, 10)
    drilled = plate + Hole(d=6, through_all=True).at(0, 0, 5)
    plan = ShapeTranslator().translate(ModelIR((drilled.to_ir(),)))
    params = plan[1].bind(["Plate"]).to_dict()["params"]
    assert drilled.to_ir().geometry.direction is None
    assert "direction" not in params
    assert "depth" not in params
    assert params["targets"] == ["Plate"]


@pytest.mark.parametrize(
    ("hole", "expected"),
    [
        (
            CounterboreHole(
                d=6, counterbore_d=12, counterbore_depth=3, direction=Vector(0, 0, -1)
            ),
            {"type": "counterbore", "cb_diameter": 12, "cb_depth": 3},
        ),
        (
            CountersinkHole(d=6, countersink_d=12, direction=Vector(0, 0, -1)),
            {"type": "countersink", "cs_diameter": 12, "cs_angle": 90},
        ),
        (
            ThreadedHole(thread="M6", depth=8, direction=Vector(0, 0, -1)),
            {"thread": "M6", "hand": "right", "modeled": False, "depth": 8},
        ),
    ],
)
@pytest.mark.verifies("VER-DRILL-OPTIONS", id="TEST-DRILL-OPTIONS")
def test_native_hole_options(hole, expected):
    model = Box(60, 40, 10) + hole.at(0, 0, 5)
    plan = ShapeTranslator().translate(ModelIR((model.to_ir(),)))
    params = plan[1].bind(["Plate"]).to_dict()["params"]
    assert all(params[key] == value for key, value in expected.items())
    if isinstance(hole, ThreadedHole):
        assert "diameter" not in params


@pytest.mark.verifies("VER-DRILL-FACE-OWNER", id="TEST-DRILL-FACE-OWNER")
def test_face_hole_receiver_identity():
    plate = Box(60, 40, 10)
    hole = Hole(d=6).on(plate.top, x=10, y=5)
    plan = ShapeTranslator().translate(ModelIR(((plate + hole).to_ir(),)))
    assert plan[1].hole_face is not None
    assert plan[1].hole_face.owner is plate.to_ir()
    with pytest.raises(ForgeError):
        Box(60, 40, 10) + hole


@pytest.mark.verifies("VER-DRILL-RADIUS", id="TEST-DRILL-RADIUS")
def test_radius_alternatives_and_symbolic_identity():
    assert Hole(r=3) == Hole(d=6)
    assert CounterboreHole(
        r=3, counterbore_r=6, counterbore_depth=3
    ) == CounterboreHole(d=6, counterbore_d=12, counterbore_depth=3)
    assert CountersinkHole(r=3, countersink_r=6) == CountersinkHole(
        d=6, countersink_d=12
    )
    assert ThreadedHole(thread="M6", r=2.5) == ThreadedHole(thread="M6", d=5)
    assert ThreadedHole(thread="M6").diameter is None
    plate = Box(60, 40, 10)
    drilled = plate + Hole(r=Parameter("bore_r_mm", 3)).on(plate.top)
    model = ModelIR((drilled.to_ir(),))
    assert [parameter.name for parameter in model.parameters] == ["bore_r_mm"]
    assert scalar_value(drilled.to_ir().geometry.diameter) == 6


@pytest.mark.parametrize(
    ("constructor", "kwargs"),
    [
        (Hole, {}),
        (Hole, {"d": 6, "r": 3}),
        (Hole, {"r": True}),
        (CounterboreHole, {"d": 6, "counterbore_depth": 3}),
        (
            CounterboreHole,
            {
                "d": 6,
                "counterbore_d": 12,
                "counterbore_r": 6,
                "counterbore_depth": 3,
            },
        ),
        (CountersinkHole, {"d": 6, "countersink_d": 12, "countersink_r": 6}),
        (ThreadedHole, {"thread": "M6", "d": 5, "r": 2.5}),
    ],
)
@pytest.mark.verifies("VER-DRILL-BAD-SIZE", id="TEST-DRILL-BAD-SIZE")
def test_invalid_radius_alternatives(constructor, kwargs):
    with pytest.raises(ForgeError):
        constructor(**kwargs)


@pytest.mark.verifies("VER-DRILL-AFTER-FILLET", id="TEST-DRILL-AFTER-FILLET")
def test_hole_application_after_fillet_preserves_exact_receiver():
    plate = Box(60, 40, 10).fillet(2, edges=Edges.VERTICAL)
    placed = Hole(r=3).on(plate.top)
    drilled = plate + placed
    intent = drilled.to_ir().geometry
    assert intent.source is plate.to_ir()
    assert intent.face.owner is plate.to_ir()
    assert intent.face.local
    assert intent.to_dict()["face_frame"] == "local"
    with pytest.raises(ForgeError, match="using"):
        plate - placed
    with pytest.raises(TypeError):
        plate | placed


@pytest.mark.verifies("VER-DRILL-API-OWNER", id="TEST-DRILL-API-OWNER")
def test_hole_family_is_owned_by_primitives3d():
    from forge.frontend import primitives3d

    for constructor in (Hole, CounterboreHole, CountersinkHole, ThreadedHole):
        assert constructor is getattr(primitives3d, constructor.__name__)
        assert constructor.__module__ == "forge.frontend.primitives3d.hole"


@pytest.mark.parametrize(
    ("constructor", "options"),
    [
        (Hole, {"d": 6}),
        (CounterboreHole, {"d": 6, "counterbore_d": 12, "counterbore_depth": 2}),
        (CountersinkHole, {"d": 6, "countersink_d": 12}),
        (ThreadedHole, {"thread": "M6"}),
    ],
)
@pytest.mark.verifies("VER-DRILL-EXTENT", id="TEST-DRILL-EXTENT")
def test_extent_contract_across_hole_family(constructor, options):
    assert constructor(**options) == constructor(**options, through_all=True)
    assert constructor(**options, depth=8) == constructor(
        **options, depth=8, through_all=False
    )
    for invalid in (
        {"depth": 8, "through_all": True},
        {"through_all": False},
        {"through_all": 1},
        {"depth": 0},
    ):
        with pytest.raises(ForgeError):
            constructor(**options, **invalid)
