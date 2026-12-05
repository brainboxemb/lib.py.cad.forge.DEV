"""Verify current reader routes against canonical normalized evidence."""

import json
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit


def audit_readers(data: Path, public: Path, base_path: str | None = None) -> None:
    """Compare rendered matrix and guide with the same revision's data."""
    search: set[str] = set()
    if base_path is not None:
        for index in public.glob("*search-data*.json"):
            search.update(
                urlsplit(key).path
                for key in json.loads(index.read_text(encoding="utf-8"))
            )
    for lane, prefix in (
        ("main", ""),
        ("dev", "dev/"),
        ("candidate", "candidate-specification-preview/"),
    ):
        source = data / "forge/modeling" / f"{lane}.json"
        if not source.is_file():
            continue
        payload = json.loads(source.read_text(encoding="utf-8"))
        root = public / prefix
        matrix_path = root / "specifications/verification-matrix/index.html"
        matrix = _read(matrix_path)
        text = matrix_path.read_text(encoding="utf-8")
        if "verification-matrix" not in matrix.ids:
            raise ValueError(f"Missing matrix compatibility anchor: {lane}")
        for value in (payload["step"], payload.get("source_sha", "Unavailable")):
            if value not in text:
                raise ValueError(f"Missing matrix provenance: {lane}")
        if lane == "candidate" and "Source revision:" not in text:
            raise ValueError("Candidate matrix must not claim qualified source")
        if matrix.rows != expected_matrix(payload):
            raise ValueError(f"Verification matrix rows differ: {lane}")
        cards = expected_guide(payload)
        guide = root / "modeling-guide/index.html"
        if cards:
            if _read(guide).cards != cards:
                raise ValueError(f"Modeling Guide cards differ: {lane}")
        elif guide.exists():
            raise ValueError(f"Unexpected Modeling Guide: {lane}")
        if base_path is not None:
            indexed = base_path + prefix + "modeling-guide/" in search
            if indexed != (bool(cards) and lane != "candidate"):
                raise ValueError(f"Modeling Guide search differs: {lane}")
        print(
            f"Native reader audit {lane}: {len(matrix.rows)} verification rows, "
            f"{len(cards)} guide cards"
        )


def expected_matrix(
    data: dict[str, Any],
) -> list[tuple[str, tuple[str, ...], tuple[str, ...]]]:
    """Derive exact counts and family links, without using presentation code."""
    specs = data["specifications"]
    families: list[tuple[dict[str, Any], set[str]]] = []
    for family in specs["families"]:
        clauses = {record["id"] for record in family["specifications"]}
        targets = clauses | set(family["api"])
        targets.update(
            item["id"]
            for item in specs["backends"]
            if clauses.intersection(item["realizes"])
        )
        families.append((family, targets))
    observed = data.get("verification")
    rows: list[tuple[str, tuple[str, ...], tuple[str, ...]]] = []
    for record in specs["verifications"]:
        identifier = record["id"]
        linked = [
            test
            for test in (observed or {}).get("tests", [])
            if identifier in test["verifies"]
        ]
        counts: Counter[str] = Counter()
        for test in linked:
            if not test["cases"]:
                counts["not collected (logical test)"] += 1
            counts.update(case["status"] for case in test["cases"])
        names, links = [], []
        for family, targets in families:
            if targets.intersection(record["verifies"]):
                names.append(family["title"])
                links.append(f"../{family['key']}/#{identifier.lower()}")
        logical = (
            "Unavailable"
            if observed is None
            else str(len(linked))
            if linked
            else "Unmapped"
        )
        cells = (
            identifier,
            ", ".join(record["verifies"]),
            ", ".join(names) or "—",
            logical,
            ", ".join(f"{key}: {value}" for key, value in sorted(counts.items()))
            or "—",
        )
        rows.append((identifier, cells, tuple(links)))
    return rows


def expected_guide(data: dict[str, Any]) -> list[tuple[str, str, str]]:
    """Select exactly the authored runnable walkthroughs in family order."""
    operations = {op["id"]: op for op in data["operations"]}
    cards = []
    for family in data["specifications"]["families"]:
        guide = family.get("guide", {})
        primary = operations.get(guide.get("example_api"), {})
        if (
            primary.get("examples")
            and guide.get("example_title")
            and guide.get("overview")
        ):
            cards.append(
                (
                    f"../specifications/{family['key']}/",
                    guide["example_title"] + " →",
                    " ".join(guide["overview"].split()),
                )
            )
    return cards


def _read(path: Path) -> "_Reader":
    reader = _Reader()
    reader.feed(path.read_text(encoding="utf-8"))
    reader.close()
    return reader


class _Reader(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.ids: set[str] = set()
        self.rows: list[tuple[str, tuple[str, ...], tuple[str, ...]]] = []
        self.cards: list[tuple[str, str, str]] = []
        self._row: str | None = None
        self._cells: list[str] = []
        self._links: list[str] = []
        self._cell: list[str] | None = None
        self._card: str | None = None
        self._parts: list[str] = []
        self._span: list[str] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        if identifier := values.get("id"):
            self.ids.add(identifier)
        if tag == "tr" and (identifier := values.get("data-verification-id")):
            self._row = identifier
            self._cells = []
            self._links = []
        if self._row is not None:
            if tag == "td":
                self._cell = []
            elif tag == "a" and (href := values.get("href")):
                self._links.append(href)
        if tag == "a" and "forge-route" in (values.get("class") or "").split():
            self._card = values.get("href")
            self._parts = []
        if self._card is not None and tag == "span":
            self._span = []

    def handle_endtag(self, tag: str) -> None:
        if self._row is not None:
            if tag == "td" and self._cell is not None:
                self._cells.append(_text(self._cell))
                self._cell = None
            elif tag == "tr":
                self.rows.append((self._row, tuple(self._cells), tuple(self._links)))
                self._row = None
        if self._card is not None:
            if tag == "span" and self._span is not None:
                self._parts.append(_text(self._span))
                self._span = None
            elif tag == "a":
                if len(self._parts) != 2:
                    raise ValueError("Invalid Modeling Guide card")
                self.cards.append((self._card, self._parts[0], self._parts[1]))
                self._card = None

    def handle_data(self, data: str) -> None:
        if self._cell is not None:
            self._cell.append(data)
        if self._span is not None:
            self._span.append(data)


def _text(parts: list[str]) -> str:
    return " ".join("".join(parts).split())
