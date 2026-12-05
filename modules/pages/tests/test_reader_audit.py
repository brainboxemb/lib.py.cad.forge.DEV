"""Verify independent reader expectations without executing Hugo or CAD."""

from forge_dev_tools.pages.reader_audit import _Reader, expected_guide, expected_matrix


def _data() -> dict:
    return {
        "operations": [{"id": "box", "examples": [{"code": "Box(1, 2, 3)"}]}],
        "specifications": {
            "families": [
                {
                    "key": "primitives3d/box",
                    "title": "Box",
                    "api": ["box"],
                    "specifications": [{"id": "SPEC-BOX"}],
                    "guide": {
                        "example_api": "box",
                        "example_title": "Make a box",
                        "overview": "A simple\n box.",
                    },
                },
                {
                    "key": "features/other",
                    "title": "Other",
                    "api": ["box"],
                    "specifications": [{"id": "SPEC-OTHER"}],
                },
            ],
            "backends": [{"id": "BKS-BOX", "realizes": ["SPEC-BOX"]}],
            "verifications": [
                {"id": "VER-BOX", "verifies": ["BKS-BOX", "box"]},
                {"id": "VER-OTHER", "verifies": ["SPEC-OTHER"]},
            ],
        },
    }


def test_matrix_keeps_shared_family_links_and_exact_counts() -> None:
    data = _data()
    assert expected_matrix(data)[0][1][-2:] == ("Unavailable", "—")
    data["verification"] = {
        "tests": [
            {
                "verifies": ["VER-BOX"],
                "cases": [{"status": "passed"}, {"status": "failed"}],
            },
            {"verifies": ["VER-BOX"], "cases": []},
        ]
    }
    rows = expected_matrix(data)
    assert rows[0] == (
        "VER-BOX",
        (
            "VER-BOX",
            "BKS-BOX, box",
            "Box, Other",
            "2",
            "failed: 1, not collected (logical test): 1, passed: 1",
        ),
        ("../primitives3d/box/#ver-box", "../features/other/#ver-box"),
    )
    assert rows[1][1][-2:] == ("Unmapped", "—")


def test_guide_uses_only_authored_runnable_examples() -> None:
    data = _data()
    assert expected_guide(data) == [
        ("../specifications/primitives3d/box/", "Make a box →", "A simple box.")
    ]
    data["operations"][0]["examples"] = []
    assert expected_guide(data) == []


def test_reader_parses_exact_cells_and_cards() -> None:
    reader = _Reader()
    reader.feed(
        '<tr data-verification-id="VER-BOX"><td>VER-BOX</td>'
        '<td><a href="../box/#ver-box">Box</a></td><td>failed: 1</td></tr>'
        '<a class="forge-route" href="../specifications/box/">'
        "<span>Make a box →</span><span>A simple box.</span></a>"
    )
    assert reader.rows == [
        ("VER-BOX", ("VER-BOX", "Box", "failed: 1"), ("../box/#ver-box",))
    ]
    assert reader.cards == [("../specifications/box/", "Make a box →", "A simple box.")]
