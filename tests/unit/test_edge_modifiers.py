"""Selector and modifier contracts independent of the CAD engine."""

import pytest

from forge import FRONT, LEFT, Anchor, Axis, Box, Edges, Faces, ForgeError, Vector
from forge.backend.solidcraft.edges import select_edges


@pytest.mark.verifies("VER-EDMOD-FILLET-INTENT", id="TEST-EDMOD-FILLET-INTENT")
def test_fillet_preserves_source_and_selection():
    source = Box(80, 50, 15, name="Plate")
    result = source.fillet(2, edges=Edges.from_faces(Faces.TOP)).to_ir().to_dict()
    assert result["name"] == "Plate"
    assert result["geometry"]["edges"]["faces"] == ["top"]
    assert result["geometry"]["source"] == source.to_ir().to_dict()


@pytest.mark.parametrize("radius", [0, -1, float("nan"), True])
@pytest.mark.verifies("VER-EDMOD-INVALID-RADIUS", id="TEST-EDMOD-INVALID-RADIUS")
def test_invalid_radius(radius):
    with pytest.raises(ForgeError):
        Box(80, 50, 15).fillet(radius)


@pytest.mark.verifies("VER-EDMOD-EMPTY-SELECTION", id="TEST-EDMOD-EMPTY-SELECTION")
def test_empty_selection_rejected():
    with pytest.raises(ForgeError):
        Box(80, 50, 15).fillet(2, edges=[])


@pytest.mark.verifies("VER-EDMOD-SEAM-EXCLUSION", id="TEST-EDMOD-SEAM-EXCLUSION")
def test_select_edges_excludes_seams_and_includes_hole_rim():
    faces = [
        {"name": "top", "exact": True, "plane_normal": [0, 0, 1]},
        {"name": "x", "exact": True, "plane_normal": [1, 0, 0]},
        {"name": "y", "exact": True, "plane_normal": [0, 1, 0]},
        {"name": "hole", "exact": True, "plane_normal": None},
    ]
    edges = [
        {
            "index": 5,
            "name": "x|y",
            "start": [1, 1, 0],
            "end": [1, 1, 10],
            "length": 10,
        },
        {
            "index": 6,
            "name": "hole",
            "start": [0, 0, 0],
            "end": [0, 0, 10],
            "length": 10,
        },
        {"index": 7, "name": "top|hole"},
        {"index": 8, "name": "top|x"},
    ]
    assert select_edges(Edges.VERTICAL, edges, faces) == (5,)
    assert select_edges(Edges.from_faces(Faces.TOP), edges, faces) == (7, 8)
    with pytest.raises(ForgeError):
        select_edges(Edges.from_faces(Faces.BOTTOM), edges, faces)


@pytest.mark.verifies("VER-EDMOD-CARDINAL-INTENT", id="TEST-EDMOD-CARDINAL-INTENT")
def test_consumer_cardinal_pair_and_direction_ir():
    selection = Box(80, 50, 15).fillet(2, edges=FRONT + LEFT).to_ir().to_dict()
    assert selection["geometry"]["edges"]["kind"] == "pair"
    assert set(selection["geometry"]["edges"]["faces"]) == {"front", "left"}
    assert Edges.parallel(Vector(4, 0, 0)) == Edges.parallel(Axis.X)
    with pytest.raises(ForgeError):
        Box(80, 50, 15).fillet(2, edges=Anchor.TOP)
    with pytest.raises(ForgeError):
        Box(80, 50, 15).fillet(2, edges=Anchor.FRONT_TOP_LEFT)


@pytest.mark.verifies("VER-EDMOD-CURVED-GROUP", id="TEST-EDMOD-CURVED-GROUP")
def test_group_selection_with_curved_adjacency():
    faces = [
        {"name": "top", "exact": True, "plane_normal": [0, 0, 1]},
        {"name": "x", "exact": True, "plane_normal": [1, 0, 0]},
        {"name": "y", "exact": True, "plane_normal": [0, 1, 0]},
        {"name": "hole", "exact": True, "plane_normal": None},
    ]
    edges = [
        {
            "index": 1,
            "name": "x|hole",
            "start": [1, 1, 0],
            "end": [1, 1, 10],
            "length": 10,
        },
        {
            "index": 2,
            "name": "hole",
            "start": [0, 0, 0],
            "end": [0, 0, 10],
            "length": 10,
        },
        {"index": 3, "name": "top|hole"},
        {
            "index": 4,
            "name": "top|y",
            "start": [0, 1, 10],
            "end": [5, 1, 10],
            "length": 5,
        },
        {
            "index": 5,
            "name": "x|y",
            "start": [1, 1, 0],
            "end": [1, 1, 10],
            "length": 10,
        },
    ]
    assert select_edges(Edges.VERTICAL, edges, faces) == (1, 5)
    assert select_edges(Edges.parallel(Axis.Z), edges, faces) == (1, 5)
    assert select_edges(Edges.parallel(Axis.X), edges, faces) == (4,)
    assert select_edges(Edges.HORIZONTAL, edges, faces) == (3, 4)
    assert select_edges(Edges.ALL, edges, faces) == (1, 3, 4, 5)
    assert select_edges(
        Edges.from_anchor(Anchor.RIGHT + Anchor.BACK), edges, faces
    ) == (5,)


@pytest.mark.parametrize(
    "options",
    [
        {"distance2": 0},
        {"distance2": -1},
        {"flip": True},
        {"flip": 1, "distance2": 2},
    ],
)
@pytest.mark.verifies("VER-EDMOD-INVALID-CHAMFER", id="TEST-EDMOD-INVALID-CHAMFER")
def test_invalid_chamfer_options(options):
    with pytest.raises(ForgeError):
        Box(80, 50, 15).chamfer(1, **options)


@pytest.mark.verifies("VER-EDMOD-CHAMFER-INTENT", id="TEST-EDMOD-CHAMFER-INTENT")
def test_asymmetric_chamfer_intent():
    body = Box(80, 50, 15)
    result = body.chamfer(2, distance2=4, flip=True, edges=FRONT + LEFT)
    geometry = result.to_ir().to_dict()["geometry"]
    assert geometry["kind"] == "chamfer"
    assert geometry["size"] == 2
    assert geometry["distance2"] == 4
    assert geometry["flip"] is True
    assert geometry["edges"]["kind"] == "pair"


@pytest.mark.verifies("VER-EDMOD-SC-FLIP-REJECTION", id="TEST-EDMOD-SC-FLIP-REJECTION")
def test_unqualified_native_flip_is_rejected_before_geometry_plan():
    from forge.backend.solidcraft.translators import ShapeTranslator
    from forge.ir.model import ModelIR

    model = Box(80, 50, 15).chamfer(2, distance2=4, flip=True, edges=FRONT + LEFT)
    with pytest.raises(ForgeError) as caught:
        ShapeTranslator().translate(ModelIR((model.to_ir(),)))
    assert caught.value.code == "BACKEND_UNSUPPORTED_OPERATION"


@pytest.mark.verifies("VER-EDMOD-UNION", id="TEST-EDMOD-UNION")
def test_group_selects_union_without_dropping_invalid_member():
    faces = [
        {"name": "top", "exact": True, "plane_normal": [0, 0, 1]},
        {"name": "x", "exact": True, "plane_normal": [1, 0, 0]},
        {"name": "y", "exact": True, "plane_normal": [0, 1, 0]},
    ]
    edges = [
        {"index": 1, "name": "top|x"},
        {"index": 2, "name": "top|y"},
    ]
    top = Edges.from_faces(Faces.TOP)
    right = Edges.from_faces(Faces.RIGHT)
    assert select_edges(right + top + right, edges, faces) == (1, 2)
    with pytest.raises(ForgeError):
        select_edges(top + Edges.from_faces(Faces.BOTTOM), edges, faces)


@pytest.mark.parametrize("kind", ["fillet", "chamfer"])
@pytest.mark.parametrize("chain", [False, True])
@pytest.mark.verifies("VER-EDMOD-TANGENT-WIRE", id="TEST-EDMOD-TANGENT-WIRE")
def test_tangent_chain_intent_and_native_command(kind, chain):
    from forge.backend.solidcraft.translators import ShapeTranslator
    from forge.ir.model import ModelIR

    body = Box(80, 50, 15)
    shape = getattr(body, kind)(1, tangent_chain=chain)
    ir = shape.to_ir()
    assert ir.geometry.tangent_chain is chain
    assert ir.to_dict()["geometry"].get("tangent_chain", False) is chain
    command = ShapeTranslator().translate(ModelIR((ir,)))[-1].command
    bound = command.bind("Body", None).bind_edges((1,))
    assert bound.to_dict()["params"]["tangent_chain"] is chain


@pytest.mark.parametrize("kind", ["fillet", "chamfer"])
@pytest.mark.parametrize("value", [1, None, "true"])
@pytest.mark.verifies("VER-EDMOD-INVALID-TANGENT", id="TEST-EDMOD-INVALID-TANGENT")
def test_tangent_chain_requires_boolean(kind, value):
    with pytest.raises(ForgeError):
        getattr(Box(80, 50, 15), kind)(1, tangent_chain=value)
