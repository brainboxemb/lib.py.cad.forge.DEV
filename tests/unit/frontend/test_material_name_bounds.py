"""Public Material name boundary without a CAD runtime."""

import pytest

from forge import ForgeError, Material


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("", None),
        ("  ", None),
        (None, None),
        (True, None),
        ("x" * 129, None),
        (" A ", "A"),
        (" " + "x" * 128 + " ", "x" * 128),
    ],
    ids=["empty", "blank", "none", "bool", "too-long", "min", "max"],
)
@pytest.mark.verifies("VER-PRES-NAME-BOUNDS", id="TEST-PRES-NAME-BOUNDS")
def test_material_name_bounds(name, expected):
    """Given: Invalid names and whitespace-padded valid length boundaries.
    When: Construct a public Material value.
    Then: Reject invalid names or preserve the exact trimmed boundary value.
    """
    if expected is None:
        with pytest.raises(ForgeError) as caught:
            Material(name, density_g_cm3=1.27)
        assert caught.value.code == "INVALID_MATERIAL"
    else:
        material = Material(name, density_g_cm3=1.27)
        assert material.name == expected
        assert material.to_dict()["name"] == expected
