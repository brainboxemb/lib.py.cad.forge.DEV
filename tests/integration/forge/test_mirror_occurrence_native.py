"""Mirror owned geometry without reflecting linked occurrence placements."""

import pytest


@pytest.mark.verifies(
    "VER-BMIRROR-OCCURRENCE-PLACEMENT", id="TEST-BMIRROR-OCCURRENCE-PLACEMENT"
)
def test_mirror_inside_independently_placed_occurrences(
    native_case, forge_session, native_query
):
    """Given: One locally reflected offset body and two linked occurrence poses.
    When: Execute the public assembly and inspect native occurrence matrices.
    Then: Both world bounds reflect only local geometry, not placement.
    """
    source = """
from forge import Box, Component, Plane
with Component("Part") as part:
    Box(10, 6, 4, name="Plate").move(x=8).mirror(Plane.YZ)
part.at(x=50, y=20, z=10, rotation=(0, 0, 90))
part.copy().at(x=-50, y=30, z=10, rotation=(0, 0, 0))
"""
    output, command = native_case("mirror_occurrence_placement")
    with forge_session(output, command) as (forge, backend):
        result = forge.execute(
            forge.load_model(source, filename="mirror_occurrence.py")
        )
        (part,) = result.created_components
        (linked,) = result.created_occurrences
        assert linked.component == part.component
        tree = native_query(backend, "component.list", {})
        definition = next(
            item for item in tree["components"] if item["id"] == part.component
        )
        assert definition["bodies"] == ["Plate"]
        occurrences = {
            item["id"]: item["transform"] for item in definition["occurrences"]
        }
        assert set(occurrences) == {part.occurrence, linked.occurrence}
        for identity, matrix in (
            (
                part.occurrence,
                [[0, 1, 0, 0], [-1, 0, 0, 0], [0, 0, 1, 0], [50, 20, 10, 1]],
            ),
            (
                linked.occurrence,
                [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, 0], [-50, 30, 10, 1]],
            ),
        ):
            for actual, expected in zip(occurrences[identity], matrix, strict=True):
                assert actual == pytest.approx(expected, abs=1e-9)
        left, right = sorted(forge.measure(), key=lambda body: body.minimum[0])
        assert all(
            body.closed and body.volume_mm3 == pytest.approx(240)
            for body in (left, right)
        )
        assert left.minimum == pytest.approx((-63, 27, 8))
        assert left.maximum == pytest.approx((-53, 33, 12))
        assert right.minimum == pytest.approx((47, 7, 8))
        assert right.maximum == pytest.approx((53, 17, 12))
        forge.save(output / "model.sc")
