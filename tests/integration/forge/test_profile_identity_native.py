"""Fixed native grid boundary identities through saved count changes."""

import json
import math

import pytest

from forge import Box, Circle2D, Faces, Parameter, Sketch
from forge.ir.model import ModelIR


@pytest.mark.verifies(
    "VER-PROFSEL-NATIVE-IDENTITIES", id="TEST-PROFSEL-NATIVE-IDENTITIES"
)
def test_fixed_grid_profiles_survive_growth_and_characterize_deletion(
    native_case, forge_session, native_query
):
    """Given: A three-circle grid with first and last initial profiles selected.
    When: Execute, save, reopen, grow then shrink the grid.
    Then: Growth preserves exact selected IDs; deletion never silently reselects.
    """
    count = Parameter("count_count", 3, unit="")
    plate = Box(100, 30, 4, name="Plate")
    with Sketch("Selected grid", plane=plate.face(Faces.TOP)) as sketch:
        seed = Circle2D(d=4).move(-20, 0)
        grid = sketch.rectangular_pattern(seed, count=(count, 1), spacing=10)
    model = plate - sketch.extrude(
        through_all=True, profiles=grid.select([(0, 0), (2, 0)])
    )
    output, command = native_case("fixed_grid_profile_identities")
    with forge_session(output, command) as (forge, backend):
        result = forge.execute(ModelIR((model.to_ir(),)))
        (sketch_id,) = result.created_sketches
        (feature_id,) = result.created_features
        initial = _circles(backend, native_query, sketch_id)
        assert set(initial.values()) == {(-20, 0), (-10, 0), (0, 0)}
        selected = {
            identity for identity, xy in initial.items() if xy in {(-20, 0), (0, 0)}
        }
        (extrusion,) = [
            item.to_dict()["params"]
            for item in backend.last_commands
            if item.to_dict()["command"] == "solid.extrude"
        ]
        assert {item["curves"][0] for item in extrusion["profiles"]} == selected
        assert all(len(item["curves"]) == 1 for item in extrusion["profiles"])
        _verify_bores(forge, backend, native_query)
        forge.save(output / "model.sc")
    with forge_session(output, command, "reopen-session.json") as (fresh, reopened):
        native_query(reopened, "doc.open", {"path": str(output / "model.sc")})
        grown = native_query(
            reopened, "parameters.change", {"name": "count_count", "expression": 5}
        )
        assert grown["errors"] == []
        current = _circles(reopened, native_query, sketch_id)
        assert set(current.values()) == {(-20, 0), (-10, 0), (0, 0), (10, 0), (20, 0)}
        assert {key: current[key] for key in selected} == {
            key: initial[key] for key in selected
        }
        _verify_bores(fresh, reopened, native_query)
        fresh.save(output / "grown.sc")

        shrunk = native_query(
            reopened, "parameters.change", {"name": "count_count", "expression": 2}
        )
        after = _circles(reopened, native_query, sketch_id)
        feature = native_query(reopened, "timeline.inspect", {"feature": feature_id})
        (output / "deletion-observation.json").write_text(
            json.dumps(
                {
                    "selected": sorted(selected),
                    "initial": initial,
                    "grown": current,
                    "shrunk": after,
                    "change": shrunk,
                    "feature": feature,
                },
                indent=2,
            )
        )
        assert set(after.values()) == {(-20, 0), (-10, 0)}
        assert len(selected - after.keys()) == 1
        assert shrunk["errors"] or feature.get("error")


def _circles(backend, query, sketch):
    observed = query(backend, "sketch.inspect", {"sketch": sketch})
    return {
        curve["id"]: tuple(round(value, 6) for value in curve["center_at"])
        for curve in observed["curves"]
        if curve["type"] == "circle" and not curve.get("construction")
    }


def _verify_bores(forge, backend, query):
    (body,) = forge.measure()
    assert body.closed and body.name == "Plate"
    assert body.volume_mm3 == pytest.approx(12000 - 2 * math.pi * 4 * 4)
    faces = query(backend, "model.faces", {"body": body.name})["faces"]
    centers = {
        tuple(round(value, 6) for value in face["cylinder"]["origin"][:2])
        for face in faces
        if face.get("cylinder") and face["cylinder"]["radius"] == pytest.approx(2)
    }
    assert centers == {(-20, 0), (0, 0)}
