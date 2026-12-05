"""Plan and bind exact Boolean edge provenance using neutral inputs only."""

import pytest

from forge.backend.solidcraft.commands.combine import CombineCommand
from forge.backend.solidcraft.edges import observe_join_inputs, validate_join_result
from forge.backend.solidcraft.translators.shape import ShapeTranslator
from forge.ir import BooleanIR, BoxIR, ExtrudeIR, Rectangle2DIR, ShapeIR
from forge.ir.shape import BodyCopyIR, BodyMirrorIR, EdgeModifierIR
from forge.shared.diagnostics import ForgeError
from forge.shared.geometry import Edges, Faces, Plane


@pytest.mark.verifies("VER-JOINEDGE-PLAN", id="TEST-JOINEDGE-PLAN")
def test_join_plan_binds_ordered_command_dependencies():
    """Given: Three independently realized tools, one copied and mirrored.
    When: Plan a modifier on two named join boundaries.
    Then: Retain the native join ordinals, not inherited names or tool handles.
    """
    base = ShapeIR(ExtrudeIR(Rectangle2DIR(10, 10), 20), name="Base")
    lip_y = ShapeIR(ExtrudeIR(Rectangle2DIR(6, 3), 16), name="LipY")
    copy = ShapeIR(BodyCopyIR(lip_y), name="LipX").rotated(0, 0, 90)
    lip_x = ShapeIR(BodyMirrorIR(copy, Plane.YZ), name="LipX")
    lug = ShapeIR(ExtrudeIR(Rectangle2DIR(2, 2), 10), name="Lug")
    first = ShapeIR(BooleanIR(base, lip_y), name="Base")
    second = ShapeIR(BooleanIR(first, lip_x), name="Base")
    body = ShapeIR(BooleanIR(second, lug), name="Base")
    selection = Edges.between(
        "Base", "LipY", faces=(Faces.RIGHT, Faces.BACK)
    ) + Edges.between("Base", "LipX", faces=(Faces.BACK, Faces.RIGHT))

    plan = ShapeTranslator().translate_shape(
        ShapeIR(EdgeModifierIR(body, 0.8, selection), name="Base")
    )
    joins = tuple(
        i for i, step in enumerate(plan) if isinstance(step.command, CombineCommand)
    )
    (a, b) = plan[-1].join_edges
    assert a is not None and b is not None
    assert len(joins) == 3
    assert a.joins == b.joins == joins
    assert (a.join, b.join) == joins[:2]
    assert plan[joins[1]].target == joins[0]
    assert plan[joins[2]].target == joins[1]
    assert a.faces == (Faces.RIGHT, Faces.BACK)
    assert b.faces == (Faces.BACK, Faces.RIGHT)
    assert not plan[-1].named_picks

    ordinary = ShapeTranslator().translate_shape(
        ShapeIR(EdgeModifierIR(body, 0.8, Edges.VERTICAL), name="Base")
    )
    assert all(not step.join_edges for step in ordinary)


@pytest.mark.verifies("VER-JOINEDGE-DIRECT", id="TEST-JOINEDGE-DIRECT")
def test_direct_primitive_join_does_not_change_existing_lowering():
    """Given: An ordinary primitive tool lowered directly onto its receiver.
    When: Request cross-operand provenance or an existing selector.
    Then: The new request fails, without forcing a temporary tool body.
    """
    base = ShapeIR(BoxIR(10, 10, 20), name="Base")
    lip = ShapeIR(BoxIR(6, 3, 16), position=(2, -5, 0), name="Lip")
    body = ShapeIR(BooleanIR(base, lip), name="Base")
    scoped = Edges.between("Base", "Lip", faces=(Faces.RIGHT, Faces.BACK))
    with pytest.raises(ForgeError, match="separately realized join operands"):
        ShapeTranslator().translate_shape(ShapeIR(EdgeModifierIR(body, 0.8, scoped)))

    plan = ShapeTranslator().translate_shape(
        ShapeIR(EdgeModifierIR(body, 0.8, Edges.VERTICAL))
    )
    assert not any(isinstance(step.command, CombineCommand) for step in plan)


@pytest.mark.verifies("VER-JOINEDGE-OBSERVE", id="TEST-JOINEDGE-OBSERVE")
def test_observation_retains_original_face_through_later_join():
    """Given: Two join tools, a same-normal distractor and a mirror suffix.
    When: Observe each relevant operand before consumption and later topology.
    Then: Only the exact original pair binds, at its current index.
    """
    right = _face("F1:right", [1, 0, 0])
    back = _face("F1:back", [0, 1, 0])
    lip_y = _face("F2:back", [0, 1, 0])
    lip_x = _face("F2:back@F5.1@F7.1", [1, 0, 0])
    first = observe_join_inputs(
        [right, back], [lip_y], Faces.RIGHT, Faces.BACK, None, select_tool=True
    )
    second = observe_join_inputs(
        [right, back], [lip_y], Faces.BACK, Faces.RIGHT, None, select_tool=False
    )
    assert first == ("F1:right", "F2:back")
    assert second == ("F1:back", None)
    after_first = [right, back, lip_y]
    assert validate_join_result(first, [_edge(6, right, lip_y)], after_first) == 6
    assert validate_join_result(second, [], after_first) is None

    second = observe_join_inputs(
        after_first, [lip_x], Faces.BACK, Faces.RIGHT, second, select_tool=True
    )
    assert second == ("F1:back", "F2:back@F5.1@F7.1")
    final = [*after_first, lip_x]
    edges = [_edge(14, right, lip_y), _edge(2, back, lip_x), _edge(8, lip_y, lip_x)]
    assert validate_join_result(first, edges, final) == 14
    assert validate_join_result(second, edges, final) == 2


@pytest.mark.parametrize("failure", ["missing", "ambiguous", "nonexact", "overlap"])
@pytest.mark.verifies("VER-JOINEDGE-BAD-INPUT", id="TEST-JOINEDGE-BAD-INPUT")
def test_observation_rejects_invalid_original_operand(failure):
    """Given: Missing, ambiguous, nonexact or shared source face identities.
    When: Capture the independent named operand cardinals.
    Then: Fail explicitly rather than choosing an area or index fallback.
    """
    right = _face("F1:right", [1, 0, 0])
    tool = _face("F2:back", [0, 1, 0])
    target = [right]
    tools = [tool]
    if failure == "missing":
        target = [_face("F1:back", [0, 1, 0])]
    elif failure == "ambiguous":
        target.append(_face("F1:right2", [1, 0, 0]))
    elif failure == "nonexact":
        right["exact"] = False
    else:
        tools.append(right)
    with pytest.raises(ForgeError):
        observe_join_inputs(
            target, tools, Faces.RIGHT, Faces.BACK, None, select_tool=True
        )


@pytest.mark.parametrize("failure", ["missing", "split", "nonexact", "unrelated"])
@pytest.mark.verifies("VER-JOINEDGE-BAD-RESULT", id="TEST-JOINEDGE-BAD-RESULT")
def test_observed_join_pair_must_survive_exactly_once(failure):
    """Given: An established exact cross-operand face pair.
    When: Later topology deletes, splits or replaces the requested boundary.
    Then: Reject rather than accepting another face or multiple native edges.
    """
    right = _face("F1:right", [1, 0, 0])
    lip = _face("F2:back@F5.1", [0, 1, 0])
    other = _face("F3:back", [0, 1, 0])
    faces = [right, lip, other]
    edges = [_edge(1, right, lip)]
    if failure == "missing":
        faces = [right, other]
        edges = [_edge(1, right, other)]
    elif failure == "split":
        edges.append({"index": 2, "name": edges[0]["name"] + "~1"})
    elif failure == "nonexact":
        lip["exact"] = False
    else:
        edges = [_edge(1, right, other)]
    with pytest.raises(ForgeError):
        validate_join_result(("F1:right", "F2:back@F5.1"), edges, faces)


def _face(name, normal):
    return {"name": name, "plane_normal": normal, "exact": True}


def _edge(index, first, second):
    return {"index": index, "name": f"{first['name']}|{second['name']}"}
