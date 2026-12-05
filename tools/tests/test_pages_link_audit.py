"""Check actual HTML paths and anchors rather than Markdown declarations."""

from pathlib import Path

from forge_dev_tools.pages.link_audit import audit


def test_rendered_links_and_fragments(tmp_path: Path) -> None:
    site = tmp_path / "candidate"
    site.mkdir()
    details = site / "details"
    details.mkdir()
    (details / "index.html").write_text(
        '<details><summary>Backend</summary><h4 id="bks-sc-box">Box</h4></details>',
        encoding="utf-8",
    )
    page = site / "index.html"
    page.write_text(
        '<div class="content"><a href="details/#bks-sc-box">Backend</a>'
        '<a href="/forge/candidate/details/#bks-sc-box">Same</a>'
        '<a href="https://example.com/elsewhere">External</a></div>'
        '<a href="theme-only/">Outside article</a>',
        encoding="utf-8",
    )
    assert audit(tmp_path, "candidate", "/forge/") == []
    page.write_text(
        '<div class="content"><a href="details/#removed">Broken anchor</a>'
        '<a href="missing/">Broken page</a><span id="duplicate"></span>'
        '<span id="duplicate"></span></div>',
        encoding="utf-8",
    )
    assert audit(tmp_path, "candidate", "/forge/") == [
        "candidate/index.html: duplicate id duplicate",
        "candidate/index.html: missing fragment details/#removed",
        "candidate/index.html: missing page missing/",
    ]


def test_missing_rendered_subtree_is_not_a_pass(tmp_path: Path) -> None:
    assert audit(tmp_path, "missing", "/forge/") == ["No rendered pages in missing"]
