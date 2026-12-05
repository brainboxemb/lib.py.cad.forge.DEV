"""Audit native chapter routes against the exact normalized evidence."""

import argparse
import json
import re
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

import yaml

from forge_dev_tools.pages.reader_audit import audit_readers

_ROUTES = {
    "main": "",
    "dev": "dev/",
    "candidate": "candidate-specification-preview/",
}
_PREFIXES = ("spec-", "bks-", "ver-")


def main() -> None:
    """Check all staged chapter lanes without running CAD."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--public", type=Path, required=True)
    parser.add_argument("--chapters", type=Path, required=True)
    parser.add_argument("--base-path")
    args = parser.parse_args()
    audit_chapters(args.data, args.public, args.chapters, base_path=args.base_path)
    audit_readers(args.data, args.public, args.base_path)


def read_chapters(path: Path) -> list[dict[str, Any]]:
    """Validate the authored navigation without depending on Hugo."""
    chapters = yaml.safe_load(path.read_text(encoding="utf-8"))["chapters"]
    if not isinstance(chapters, list) or not chapters:
        raise ValueError("No specification chapters")
    identifiers: set[str] = set()
    families: set[str] = set()
    for chapter in chapters:
        identifier = chapter["id"]
        keys = chapter["families"]
        if (
            not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", identifier)
            or identifier == "verification-matrix"
            or identifier in identifiers
            or not chapter.get("title")
            or not chapter.get("intro")
            or not isinstance(keys, list)
            or not keys
        ):
            raise ValueError(
                f"Invalid or duplicate specification chapter: {identifier}"
            )
        identifiers.add(identifier)
        for key in keys:
            if not re.fullmatch(r"[a-z0-9-]+(?:/[a-z0-9-]+)+", key) or key in families:
                raise ValueError(f"Invalid or duplicate chapter family: {key}")
            families.add(key)
    return chapters


def audit_chapters(
    data: Path, public: Path, config: Path, *, base_path: str | None = None
) -> None:
    """Audit the native chapter routes, examples, compatibility and search."""
    chapters = read_chapters(config)
    search: set[str] = set()
    if base_path is not None:
        for index in public.glob("*search-data*.json"):
            search.update(
                urlsplit(key).path
                for key in json.loads(index.read_text(encoding="utf-8"))
            )
        has_current_data = any(
            (data / "forge/modeling" / f"{lane}.json").is_file()
            for lane in ("main", "dev")
        )
        if has_current_data and not search:
            raise ValueError("Current search index missing or empty")
    for lane, prefix in _ROUTES.items():
        source = data / "forge/modeling" / f"{lane}.json"
        payload = (
            json.loads(source.read_text(encoding="utf-8")) if source.is_file() else None
        )
        root = public / prefix / "specifications"
        available = []
        for chapter in chapters:
            keys = chapter["families"]
            page = root / chapter["id"] / "index.html"
            expected = (
                expected_records(payload["specifications"], keys)
                if payload is not None
                else None
            )
            if expected is None:
                if page.exists():
                    raise ValueError(
                        f"Unexpected chapter without complete data: {lane}"
                    )
                continue
            if payload is None:
                raise ValueError(f"Missing chapter payload: {lane}")
            available.append(chapter["id"])
            _audit_chapter(lane, page, payload, keys, expected)
        if payload is not None:
            _audit_navigation(root, payload, available)
            if base_path is not None:
                _audit_search(
                    search, base_path + prefix + "specifications/", lane, available
                )


def _audit_navigation(
    root: Path, payload: dict[str, Any], available: list[str]
) -> None:
    parser = _Anchors()
    parser.feed((root / "index.html").read_text(encoding="utf-8"))
    required = {identifier + "/" for identifier in available}
    required.add("verification-matrix/")
    categories: dict[str, set[str]] = {}
    for family in payload["specifications"]["families"]:
        key = family["key"]
        parts = key.split("/")
        for depth in range(1, len(parts)):
            parent = "/".join(parts[:depth])
            categories.setdefault(parent, set()).add(parts[depth] + "/")
        required.add(key + "/")
        page = root / key / "index.html"
        if not page.is_file():
            raise ValueError(f"Missing compatibility family: {key}")
        family_parser = _Anchors()
        family_parser.feed(page.read_text(encoding="utf-8"))
        expected = expected_records(payload["specifications"], [key])
        if expected is None:
            raise ValueError(f"Missing canonical family: {key}")
        actual = {
            identifier: count
            for identifier, count in family_parser.ids.items()
            if identifier.startswith(_PREFIXES)
        }
        if actual != {identifier.lower(): 1 for identifier in expected}:
            raise ValueError(f"Compatibility family anchors differ: {key}")
    for key, children in categories.items():
        page = root / key / "index.html"
        if not page.is_file():
            raise ValueError(f"Missing compatibility category: {key}")
        category_parser = _Anchors()
        category_parser.feed(page.read_text(encoding="utf-8"))
        if not children.issubset(category_parser.links):
            raise ValueError(
                f"Missing category links: {key}: "
                f"{sorted(children - category_parser.links)}"
            )
    if not required.issubset(parser.links):
        raise ValueError(
            f"Missing specification index links: {sorted(required - parser.links)}"
        )


def _audit_search(search: set[str], root: str, lane: str, available: list[str]) -> None:
    actual = {route for route in search if route.startswith(root)}
    expected = {root, root + "verification-matrix/"}
    expected.update(root + identifier + "/" for identifier in available)
    if lane == "candidate":
        expected = set()
    if actual != expected:
        raise ValueError(
            f"Specification search routes differ in {lane}: "
            f"missing {sorted(expected - actual)}, extra {sorted(actual - expected)}"
        )


def _audit_chapter(
    lane: str,
    page: Path,
    payload: dict[str, Any],
    keys: list[str],
    expected: set[str],
) -> None:
    parser = _Anchors()
    text = page.read_text(encoding="utf-8")
    parser.feed(text)
    actual = {
        identifier: count
        for identifier, count in parser.ids.items()
        if identifier.startswith(_PREFIXES)
    }
    wanted = {identifier.lower(): 1 for identifier in expected}
    if actual != wanted:
        raise ValueError(
            f"Chapter records differ in {lane}: missing "
            f"{sorted(wanted.keys() - actual.keys())}, extra "
            f"{sorted(actual.keys() - wanted.keys())}, duplicates "
            f"{sorted(key for key, count in actual.items() if count != 1)}"
        )
    if "Source revision:" not in text or "Qualified source:" in text:
        raise ValueError(f"Incorrect chapter provenance label: {lane}")
    if lane == "candidate" and "not an accepted release" not in text:
        raise ValueError("Missing candidate release warning")
    if parser.record_headings:
        raise ValueError(
            f"Controlled record IDs in navigation headings: {parser.record_headings}"
        )
    expected_examples = primary_examples(payload, keys)
    actual_examples = {
        key: "".join(parts).rstrip("\n") for key, parts in parser.examples.items()
    }
    if actual_examples != expected_examples:
        raise ValueError(f"Canonical chapter examples differ: {lane}")
    for field in ("step", "source_sha", "qualification"):
        if payload[field] not in text:
            raise ValueError(f"Missing chapter provenance {field}: {lane}")
    print(
        f"Native chapter {lane}/{page.parent.name}: "
        f"{len(wanted)} exact controlled record anchors"
    )


def expected_records(specs: dict[str, Any], keys: list[str]) -> set[str] | None:
    """Independently derive the required records from canonical relations."""
    families = {family["key"]: family for family in specs["families"]}
    if not set(keys).issubset(families):
        return None
    ids: set[str] = set()
    for key in keys:
        family = families[key]
        clauses = {record["id"] for record in family["specifications"]}
        backends = {
            record["id"]
            for record in specs["backends"]
            if clauses.intersection(record["realizes"])
        }
        targets = clauses | backends | set(family["api"])
        verification = {
            record["id"]
            for record in specs["verifications"]
            if targets.intersection(record["verifies"])
        }
        selected = clauses | backends | verification
        if ids.intersection(selected):
            raise ValueError(f"Duplicate controlled records in chapter: {key}")
        ids.update(selected)
    return ids


def primary_examples(payload: dict[str, Any], keys: list[str]) -> dict[str, str]:
    """Independently select canonical examples in authored family API order."""
    operations = {item["id"]: item for item in payload.get("operations", [])}
    families = {item["key"]: item for item in payload["specifications"]["families"]}
    examples = {}
    for key in keys:
        family = families[key]
        selected = [operations[api] for api in family["api"] if api in operations]
        preferred = family.get("guide", {}).get("example_api")
        primary = next(
            (item for item in selected if item["id"] == preferred),
            selected[0] if selected else None,
        )
        if primary and primary["examples"]:
            examples[key.replace("/", "-")] = primary["examples"][0]["code"].rstrip(
                "\n"
            )
    return examples


class _Anchors(HTMLParser):
    def __init__(self) -> None:
        """Collect HTML anchor identities."""
        super().__init__()
        self.ids: Counter[str] = Counter()
        self.links: set[str] = set()
        self.record_headings: list[str] = []
        self.examples: dict[str, list[str]] = {}
        self._family: str | None = None
        self._capture = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Count each rendered anchor."""
        attributes = dict(attrs)
        if tag == "a" and (href := attributes.get("href")):
            self.links.add(href)
        if (
            tag == "section"
            and "forge-specification-family" in (attributes.get("class") or "").split()
        ):
            self._family = attributes.get("aria-labelledby")
        if tag == "pre" and self._family is not None:
            self.examples.setdefault(self._family, [])
            self._capture = True
        if identifier := attributes.get("id"):
            self.ids[identifier] += 1
            if tag in {"h1", "h2", "h3", "h4", "h5", "h6"} and identifier.startswith(
                _PREFIXES
            ):
                self.record_headings.append(identifier)

    def handle_endtag(self, tag: str) -> None:
        """End capture at the example block or family boundary."""
        if tag == "pre":
            self._capture = False
        elif tag == "section":
            self._family = None

    def handle_data(self, data: str) -> None:
        """Collect the actual highlighted Python code as plain text."""
        if self._capture and self._family is not None:
            self.examples[self._family].append(data)


if __name__ == "__main__":
    main()
