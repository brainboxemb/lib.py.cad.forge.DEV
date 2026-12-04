"""Qualify exact fillets and radius recomputation on three practical selections."""

import json
from dataclasses import asdict

import pytest


@pytest.mark.parametrize(
    "kind, initial, edited",
    [
        ("vertical", 59948.49555921539, 59884.115008234614),
        ("top", 59779.88194080924, 59508.18569905617),
        ("hole", 58268.769288058764, 58222.59526930639),
    ],
)
@pytest.mark.verifies(
    "VER-EDMOD-NATIVE-FILLET-EDIT", id="TEST-EDMOD-NATIVE-FILLET-EDIT"
)
def test_fillet(
    kind, initial, edited, native_case, native_query, forge_session, snapshot_examples
):
    """Given: A documented fillet on vertical, top or hole edges.
    When: Execute, save, reopen and edit the radius in the native design.
    Then: The same closed body has the independently recorded expected volumes.
    """
    name = f"fillet_{kind}"
    output, command = native_case(name)
    folder = snapshot_examples / name
    with forge_session(output, command) as (forge, backend):
        model = forge.load_file_model(folder / "model.py")
        assert model.to_dict() == json.loads((folder / "expected-ir.yml").read_text())
        result = forge.execute(model)
        before = forge.measure()
        assert len(before) == 1 and before[0].closed
        assert before[0].volume_mm3 == pytest.approx(initial)
        forge.save(output / "model.sc")
        forge.screenshot(output / "preview.png")
    with forge_session(output, command, "reopen-session.json") as (fresh, reopened):
        native_query(reopened, "doc.open", {"path": str(output / "model.sc")})
        changed = native_query(
            reopened, "parameters.change", {"name": "radius_mm", "expression": 3}
        )
        assert changed["errors"] == []
        after = fresh.measure()
        assert len(after) == 1 and after[0].closed
        assert after[0].name == before[0].name
        assert after[0].volume_mm3 == pytest.approx(edited)
        fresh.save(output / "edited.sc")
    (output / "ir.json").write_text(json.dumps(model.to_dict(), indent=2))
    (output / "execution.json").write_text(
        json.dumps({**asdict(result), "status": "passed"}, indent=2)
    )
    (output / "verification.json").write_text(
        json.dumps(
            {
                "result": "passed",
                "execution_id": result.execution_id,
                "bodies": [asdict(b) for b in before],
                "edited": [asdict(b) for b in after],
            },
            indent=2,
        )
    )
