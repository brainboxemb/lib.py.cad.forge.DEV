"""Cheap component presentation intent, identity and command plan checks."""

import pytest

from forge import Box, Component, ForgeError, Material, Parameter, component
from forge.backend.solidcraft.translators.shape import ShapeTranslator
from forge.frontend.authoring import collect_roots
from forge.ir.model import ModelIR


@pytest.mark.verifies("VER-PRES-CONTEXT", id="TEST-PRES-CONTEXT")
def test_context_and_fluent_defaults_match():
    material = Material(" PETG ", density_g_cm3=1.27, color="#30343b")
    with Component("Part", material=material, appearance="#112233") as first:
        Box(10, 10, 5)
    with Component("Part") as second:
        Box(10, 10, 5)
    assert second.with_appearance("#112233").with_material(material) is second
    assert first.to_ir() == second.to_ir()
    assert first.to_ir().material is material
    assert first.to_ir().appearance == "#112233"
    assert not ModelIR((first.to_ir(),)).parameters


@pytest.mark.verifies("VER-PRES-FACTORY", id="TEST-PRES-FACTORY")
def test_existing_factory_fields_not_intercepted():
    @component
    class Part:
        def __init__(self, material=None, appearance=None):
            self.material = material
            self.appearance = appearance

        def build(self):
            return (
                Box(10, 10, 5)
                .with_material(self.material, density_g_cm3=1.27)
                .with_appearance(self.appearance)
            )

    part = Part(material="PETG", appearance="#112233")
    body = part.to_ir().objects[0]
    assert body.material.name == "PETG"
    assert body.appearance == "#112233"
    assert part.to_ir().material is None


@pytest.mark.parametrize("action", ["copy", "move", "to_ir", "child", "feature"])
@pytest.mark.verifies("VER-PRES-EXPOSURE", id="TEST-PRES-EXPOSURE")
def test_assignment_after_exposure_rejected(action):
    with collect_roots():
        with Component("Part") as part:
            Box(10, 10, 5)
            with Component("Nested"):
                Box(1, 1, 1)
        if action in {"child", "feature"}:
            try:
                getattr(part, action)("Nested")
            except ForgeError:
                pass
        elif action == "move":
            part.move(x=10)
        else:
            getattr(part, action)()
        intent = part.to_ir()
        with pytest.raises(ForgeError, match="before exposing"):
            part.with_appearance("#112233")
        assert part.to_ir() is intent


@pytest.mark.verifies("VER-PRES-LINK-INTENT", id="TEST-PRES-LINK-INTENT")
def test_frozen_child_and_linked_definition_identity():
    material = Material("PETG", density_g_cm3=1.27)
    with Component("Parent") as parent:
        with Component("Part") as part:
            Box(10, 10, 5)
        part.with_material(material)
        copy = part.copy()
    definition = parent.to_ir().objects[0]
    assert copy.to_ir().source is definition
    assert definition.material is material
    with pytest.raises(ForgeError, match="before exposing"):
        part.with_material(material)


@pytest.mark.verifies("VER-PRES-PRECEDENCE-PLAN", id="TEST-PRES-PRECEDENCE-PLAN")
def test_plan_explicit_copy_annotations_and_default_precedence():
    petg = Material("PETG", density_g_cm3=1.27, color="#30343B")
    with Component("Part", material=petg, appearance="#202020") as part:
        Box(10, 10, 5, name="Default")
        seed = (
            Box(10, 10, 6, name="Seed")
            .with_material("Aluminum", density_g_cm3=2.7)
            .with_appearance("#112233")
        )
        seed.copy(name="Copy").move(x=20)
        Box(10, 10, 7, name="Color").with_appearance("#FF8000")
        Box(10, 10, 8, name="Metal").with_material("Aluminum", density_g_cm3=2.7)
    owner = part.to_ir()
    commands, roots = ShapeTranslator().plan_model(ModelIR(owner.objects), owner=owner)
    selected = [commands[i] for i in roots]
    assert [step.material.name for step in selected] == [
        "PETG",
        "Aluminum",
        "Aluminum",
        "PETG",
        "Aluminum",
    ]
    assert [step.appearance for step in selected] == [
        "#202020",
        "#112233",
        "#112233",
        "#FF8000",
        "#202020",
    ]


@pytest.mark.verifies("VER-PRES-INVALID-COMPONENT", id="TEST-PRES-INVALID-COMPONENT")
def test_invalid_component_defaults_rejected():
    with pytest.raises(ForgeError):
        Component("Part", material="PETG")
    with pytest.raises(ForgeError):
        Component("Part", appearance="orange")
    with pytest.raises(ForgeError):
        Material("PETG", density_g_cm3=0)


@pytest.mark.verifies("VER-PRES-CONFIG-SEAL", id="TEST-PRES-CONFIG-SEAL")
def test_configuration_seals_component_defaults():
    height = Parameter("height_mm", 5)
    with collect_roots():
        with Component("Part") as part:
            Box(10, 10, height)
        part.with_material(Material("PETG", density_g_cm3=1.27))
        part.configure(active="A", columns=(height,), rows={"A": (5,)})
        with pytest.raises(ForgeError, match="before exposing"):
            part.with_appearance("#112233")


@pytest.mark.verifies("VER-PRES-MULTIBODY-GUARD", id="TEST-PRES-MULTIBODY-GUARD")
def test_multi_body_pattern_defaults_fail_before_execution():
    with Component("Part", material=Material("PETG", density_g_cm3=1.27)) as part:
        Box(10, 10, 5).linear_pattern(count=2, spacing=20)
    owner = part.to_ir()
    with pytest.raises(ForgeError, match="single-body roots"):
        ShapeTranslator().plan_model(ModelIR(owner.objects), owner=owner)
