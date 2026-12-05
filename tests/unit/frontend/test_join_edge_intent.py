"""Public named operand edge intent, independent of any native runtime."""

import pytest

from forge import Edges, Faces, ForgeError, Plane, Rectangle2D


@pytest.mark.verifies("VER-JOINEDGE-INTENT", id="TEST-JOINEDGE-INTENT")
def test_join_between_retains_order_and_original_receiver():
    """Given: A named base and a moved lip with a mirrored independent copy.
    When: Combine two ordered operand-scoped selectors on the joined body.
    Then: Neutral intent retains each exact source label and direction.
    """
    base = Rectangle2D(10, 10).extrude(20, name="Base")
    lip_y = Rectangle2D(6, 3).extrude(16, name="LipY").move(z=2)
    lip_x = lip_y.copy(name="LipX").rotate(z=90).mirror(Plane.YZ)
    body = base + lip_y + lip_x
    first = Edges.between("Base", "LipY", faces=(Faces.RIGHT, Faces.BACK))
    second = Edges.between("Base", "LipX", faces=(Faces.BACK, Faces.RIGHT))

    model = body.fillet(0.8, edges=first + second).to_ir()
    assert model.name == "Base"
    assert first.to_dict() == {
        "kind": "join_between",
        "faces": ["right", "back"],
        "points": [],
        "names": ["Base", "LipY"],
    }
    assert model.geometry.edges.to_dict()["members"] == [
        first.to_dict(),
        second.to_dict(),
    ]


@pytest.mark.verifies("VER-JOINEDGE-OVERLOADS", id="TEST-JOINEDGE-OVERLOADS")
def test_old_between_overloads_are_unchanged():
    """Given: Existing named and cardinal selectors and new scoped directions.
    When: Construct each independently, including equal scoped directions.
    Then: Old serialization is unchanged; scoped faces are not global pairs.
    """
    assert Edges.between("a", "b").to_dict() == {
        "kind": "between",
        "faces": [],
        "points": [],
        "names": ["a", "b"],
    }
    assert Edges.between(Faces.TOP, Faces.RIGHT).to_dict() == {
        "kind": "pair",
        "faces": ["top", "right"],
        "points": [],
    }
    scoped = Edges.between("Base", "Lip", faces=(Faces.RIGHT, Faces.RIGHT))
    assert scoped.kind == "join_between"
    assert scoped.faces == (Faces.RIGHT, Faces.RIGHT)


@pytest.mark.parametrize(
    "first, second, faces",
    [
        ("Base", "Base", (Faces.RIGHT, Faces.BACK)),
        ("", "Lip", (Faces.RIGHT, Faces.BACK)),
        (" Base", "Lip", (Faces.RIGHT, Faces.BACK)),
        ("Base", "Lip", (Faces.RIGHT,)),
        ("Base", "Lip", (Faces.RIGHT, Faces.RIM_TOP)),
        ("Base", "Lip", ("right", "back")),
        (Faces.RIGHT, "Lip", (Faces.RIGHT, Faces.BACK)),
        ("Base", Faces.BACK, (Faces.RIGHT, Faces.BACK)),
    ],
)
@pytest.mark.verifies("VER-JOINEDGE-INVALID", id="TEST-JOINEDGE-INVALID")
def test_invalid_scoped_selector_fails(first, second, faces):
    """Given: Invalid named operand roles or cardinal directions.
    When: Construct the scoped selector.
    Then: Reject invalid intent without a backend.
    """
    with pytest.raises(ForgeError, match="Expected"):
        Edges.between(first, second, faces=faces)


@pytest.mark.parametrize(
    "receiver, tool",
    [("Lip", "Base"), ("Base", "Missing"), ("Other", "Lip")],
)
@pytest.mark.verifies("VER-JOINEDGE-ROLES", id="TEST-JOINEDGE-ROLES")
def test_join_requires_exact_source_roles(receiver, tool):
    """Given: A named original receiver and one joined tool.
    When: Request an unrelated or reversed source role.
    Then: Reject rather than searching global names.
    """
    base = Rectangle2D(10, 10).extrude(20, name="Base")
    lip = Rectangle2D(6, 3).extrude(16, name="Lip")
    body = base + lip
    with pytest.raises(ForgeError, match="unique named receiver and tool"):
        body.fillet(
            0.8,
            edges=Edges.between(receiver, tool, faces=(Faces.RIGHT, Faces.BACK)),
        )


@pytest.mark.verifies("VER-JOINEDGE-HISTORY", id="TEST-JOINEDGE-HISTORY")
def test_join_rejects_repeated_roles_and_intervening_cut():
    """Given: Repeated tool labels or a cut after an otherwise valid join.
    When: Select an edge by the named Boolean operands.
    Then: Reject ambiguous and unsupported material history.
    """
    base = Rectangle2D(10, 10).extrude(20, name="Base")
    lip = Rectangle2D(6, 3).extrude(16, name="Lip")
    duplicate = Rectangle2D(2, 2).extrude(10, name="Lip")
    cutter = Rectangle2D(1, 1).extrude(5, name="Cutter")
    edges = Edges.between("Base", "Lip", faces=(Faces.RIGHT, Faces.BACK))

    with pytest.raises(ForgeError, match="unique named receiver and tool"):
        (base + lip + duplicate).fillet(0.8, edges=edges)
    with pytest.raises(ForgeError, match="uninterrupted join history"):
        (base + lip - cutter).fillet(0.8, edges=edges)
