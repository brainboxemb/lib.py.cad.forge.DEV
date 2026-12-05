"""Public component defaults, native material ownership and saved edits."""

import json
from collections import Counter
from dataclasses import asdict

import pytest

from forge import Box, ForgeError
from forge.ir.model import ModelIR


@pytest.mark.verifies("VER-PRES-COMPONENT-NATIVE", id="TEST-PRES-COMPONENT-NATIVE")
def test_component_presentation(
    native_case, forge_session, native_session, native_query, snapshot_examples
):
    """Given: Direct defaults, explicit overrides, nested and linked components.
    When: Execute the documented example, save and reopen, edit height.
    Then: Every occurrence has the correct density, RGB and exact volume.
    """
    output, command = native_case("component_presentation")
    query = native_query
    with forge_session(output, command) as (forge, backend):
        model = forge.load_file_model(
            snapshot_examples / "component_presentation" / "model.py"
        )
        result = forge.execute(model)
        assert len(result.created_components) == 4
        (linked,) = result.created_occurrences
        bracket = next(
            item for item in result.created_components if item.name == "Bracket"
        )
        assert linked.component == bracket.component
        measured = _verify(backend, query, 5)
        commands = [item.to_dict() for item in backend.last_commands]
        material_creates = [
            item["params"]["name"]
            for item in commands
            if item["command"] == "material.create"
        ]
        assert set(material_creates) == {
            "PETG prototype",
            "Aluminum prototype",
            "Wood prototype",
        }
        assert len(material_creates) == 3
        forge.save(output / "model.sc")
        forge.screenshot(output / "preview.png")
        (output / "ir.json").write_text(json.dumps(model.to_dict(), indent=2))
        (output / "execution.json").write_text(
            json.dumps(
                {**asdict(result), "status": "passed", "commands": commands}, indent=2
            )
        )
        (output / "verification.json").write_text(
            json.dumps(
                {
                    "result": "passed",
                    "execution_id": result.execution_id,
                    "bodies": [asdict(body) for body in measured],
                },
                indent=2,
            )
        )
    with native_session(output, command, "reopen-session.json") as backend:
        query(backend, "doc.open", {"path": str(output / "model.sc")})
        _verify(backend, query, 5)
        change = query(
            backend, "parameters.change", {"name": "height_mm", "expression": 4}
        )
        assert change["errors"] == []
        _verify(backend, query, 4)
        backend.save(output / "edited.sc")


@pytest.mark.verifies("VER-PRES-COMPONENT-CONFLICT", id="TEST-PRES-COMPONENT-CONFLICT")
def test_component_material_conflict_before_native_edits(native_case, forge_session):
    """Given: Two components with conflicting case-insensitive material names.
    When: Execute the model through the public Forge engine.
    Then: Reject before creating any native material or geometry.
    """
    output, command = native_case("component_material_conflict")
    source = """
from forge import Box, Component, Material
with Component("A", material=Material("PETG", density_g_cm3=1.27)):
    Box(10, 10, 5)
with Component("B", material=Material("petg", density_g_cm3=2)):
    Box(10, 10, 5)
"""
    with forge_session(output, command) as (forge, backend):
        model = forge.load_model(source, filename="conflict.py")
        with pytest.raises(ForgeError, match="petg|PETG"):
            forge.execute(model)
        assert backend.measure() == ()
        assert backend.last_commands == ()


@pytest.mark.verifies("VER-PRES-COMPONENT-COPY", id="TEST-PRES-COMPONENT-COPY")
def test_component_copy_default_override(native_case, forge_session, native_query):
    """Given: A body with explicit material/color and its independent copy.
    When: Apply component defaults and a different physical material to the copy.
    Then: Both explicit colors survive and the copy has the requested density.
    """
    output, command = native_case("component_presentation_copy")
    source = """
from forge import Box, Component, Material
petg = Material("PETG prototype", density_g_cm3=1.27, color="#30343B")
with Component("Part", material=petg, appearance="#202020"):
    seed = Box(10, 10, 5, name="Seed").with_material(
        "Aluminum prototype", density_g_cm3=2.7
    ).with_appearance("#112233")
    seed.copy(name="Copied").move(x=20).with_material(
        "PETG prototype", density_g_cm3=1.27, color="#30343B"
    )
"""
    with forge_session(output, command) as (forge, backend):
        model = forge.load_model(source, filename="copy.py")
        forge.execute(model)
        mass = native_query(
            backend, "assembly.mass_properties", {"every_placement": True}
        )
        bodies = {
            body["name"]: body
            for occurrence in mass["occurrences"]
            for body in occurrence["bodies"]
        }
        assert set(bodies) == {"Seed", "Copied"}
        for name, material, density in (
            ("Seed", "Aluminum prototype", 2.7),
            ("Copied", "PETG prototype", 1.27),
        ):
            body = bodies[name]
            assert body["volume_mm3"] == pytest.approx(500)
            assert body["material"] == material
            assert body["mass_kg"] == pytest.approx(500 * density / 1e6)
            look = native_query(backend, "appearance.list", {"body": name})
            assert look["body"]["appearance"]["color"].upper() == "#112233"
        assert len(backend.measure()) == 2


@pytest.mark.verifies("VER-PRES-EXISTING-CONFLICT", id="TEST-PRES-EXISTING-CONFLICT")
def test_existing_document_material_conflict(native_case, forge_session, native_query):
    """Given: A native user material and a native built-in material.
    When: Author incompatible or reserved-name definitions in the same document.
    Then: Reject before geometry and preserve the original definitions.
    """
    for name, authored_name, density, user in (
        ("Existing prototype", "EXISTING PROTOTYPE", 2.0, True),
        ("Steel", "steel", 7.85, False),
    ):
        kind = "user" if user else "builtin"
        output, command = native_case(f"existing_material_conflict_{kind}")
        with forge_session(output, command) as (forge, backend):
            if user:
                native_query(
                    backend,
                    "material.create",
                    {
                        "name": "Existing prototype",
                        "density_g_cm3": 1.27,
                        "color": "#30343B",
                    },
                )
            original = native_query(backend, "material.inspect", {"material": name})
            assert original.get("user", False) is user
            body = Box(10, 10, 5).with_material(authored_name, density_g_cm3=density)
            with pytest.raises(ForgeError) as caught:
                forge.execute(ModelIR((body.to_ir(),)))
            assert caught.value.code == "MATERIAL_CONFLICT"
            assert backend.measure() == ()
            assert [item.to_dict()["command"] for item in backend.last_commands] == [
                "material.list",
                "material.inspect",
            ]
            assert (
                native_query(backend, "material.inspect", {"material": name})
                == original
            )


def _verify(backend, query, height):
    mass = query(backend, "assembly.mass_properties", {"every_placement": True})
    observed = Counter()
    expected = {
        100 * height: ("PETG prototype", 1.27, "#202020", 2),
        600: ("Aluminum prototype", 2.7, "#202020", 2),
        700: ("PETG prototype", 1.27, "#FF8000", 2),
        800: ("Wood prototype", 0.7, "#B08040", 2),
        900: ("Aluminum prototype", 2.7, "#AABBCC", 1),
    }
    for occurrence in mass["occurrences"]:
        for body in occurrence["bodies"]:
            volume = round(body["volume_mm3"])
            name, density, color, _ = expected[volume]
            assert body["volume_mm3"] == pytest.approx(volume)
            assert body["material"] == name
            assert body["density_g_cm3"] == pytest.approx(density)
            assert body["mass_kg"] == pytest.approx(volume * density / 1e6)
            look = query(backend, "appearance.list", {"body": body["name"]})
            assert look["body"]["appearance"]["color"].upper() == color
            observed[volume] += 1
    assert observed == Counter({v: item[3] for v, item in expected.items()})
    measured = backend.measure()
    positions = {
        100 * height: (0, 100),
        600: (20, 120),
        700: (40, 140),
        800: (30, 130),
        900: (200,),
    }
    assert len(measured) == 9
    observed_positions = Counter()
    for body in measured:
        assert body.closed
        volume = round(body.volume_mm3)
        assert volume in expected
        assert body.volume_mm3 == pytest.approx(volume)
        x = round((body.minimum[0] + body.maximum[0]) / 2)
        assert body.minimum == pytest.approx((x - 5, -5, -volume / 200))
        assert body.maximum == pytest.approx((x + 5, 5, volume / 200))
        observed_positions[(volume, x)] += 1
    assert observed_positions == Counter(
        (volume, x) for volume, values in positions.items() for x in values
    )
    return measured
