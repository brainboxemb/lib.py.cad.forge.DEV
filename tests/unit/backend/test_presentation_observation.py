"""Scripted presentation assignment response validation."""

import pytest

from forge.backend.solidcraft.presentation import apply_presentation
from forge.ir.presentation import MaterialIR
from forge.shared.diagnostics import ForgeError


@pytest.mark.parametrize(
    ("command", "response"),
    [
        ("material.assign", {"material": "Other", "bodies": ["Part"]}),
        ("material.assign", {"material": "PETG", "bodies": ["Other"]}),
        (
            "appearance.assign",
            {"bodies": ["Other"], "appearance": {"color": "#112233"}},
        ),
        (
            "appearance.assign",
            {"bodies": ["Part"], "appearance": {"color": "#445566"}},
        ),
        ("appearance.assign", {"bodies": ["Part"]}),
    ],
    ids=["material", "material-body", "appearance-body", "color", "missing-look"],
)
@pytest.mark.verifies("VER-PRES-BAD-OBSERVATION", id="TEST-PRES-BAD-OBSERVATION")
def test_invalid_assignment_observation(command, response):
    """Given: A matching existing material and one invalid assignment reply.
    When: Apply physical material and explicit appearance to the observed body.
    Then: Reject the wrong identity or color and never report success.
    """
    calls = []
    replies = {
        "material.list": {"materials": [{"name": "PETG"}]},
        "material.inspect": {
            "name": "PETG",
            "user": True,
            "density_g_cm3": 1.27,
        },
        "material.assign": {"material": "PETG", "bodies": ["Part"]},
        "appearance.assign": {
            "bodies": ["Part"],
            "appearance": {"color": "#112233"},
        },
    }
    replies[command] = response

    def call(request):
        wire = request.to_dict()
        calls.append(wire)
        return replies[wire["command"]]

    with pytest.raises(ForgeError) as caught:
        apply_presentation(call, "Part", MaterialIR("PETG", 1.27), "#112233")
    assert caught.value.code == "INVALID_NATIVE_RESPONSE"
    expected = [
        {"command": "material.list", "params": {}},
        {"command": "material.inspect", "params": {"material": "PETG"}},
        {
            "command": "material.assign",
            "params": {"bodies": ["Part"], "material": "PETG"},
        },
    ]
    if command == "appearance.assign":
        expected.append(
            {
                "command": "appearance.assign",
                "params": {"bodies": ["Part"], "color": "#112233"},
            }
        )
    assert calls == expected
