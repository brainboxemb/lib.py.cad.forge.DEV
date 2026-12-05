"""Audit local links and fragment identities in rendered reader pages."""

import argparse
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


def audit(root: Path, subtree: str, base_path: str) -> list[str]:
    """Report broken local content links and duplicate HTML IDs."""
    root = root.resolve()
    pages = sorted((root / subtree).rglob("index.html"))
    if not pages:
        return [f"No rendered pages in {subtree}"]
    errors = []
    cache: dict[Path, _Page] = {}

    def read(path: Path) -> _Page:
        if path not in cache:
            parser = _Page()
            parser.feed(path.read_text(encoding="utf-8"))
            cache[path] = parser
        return cache[path]

    for path in pages:
        page = read(path)
        name = path.relative_to(root).as_posix()
        for identifier, count in sorted(page.ids.items()):
            if count > 1:
                errors.append(f"{name}: duplicate id {identifier}")
        for href in page.links:
            url = urlsplit(href)
            if url.scheme or url.netloc:
                continue
            target = unquote(url.path)
            fragment = unquote(url.fragment)
            if not target:
                destination = path
            elif target.startswith(base_path):
                destination = root / target.removeprefix(base_path)
            elif target.startswith("/"):
                continue
            else:
                destination = path.parent / target
            destination = destination.resolve()
            if not destination.is_relative_to(root):
                errors.append(f"{name}: link outside site {href}")
                continue
            if destination.is_dir():
                destination /= "index.html"
            if not destination.is_file():
                errors.append(f"{name}: missing page {href}")
            elif (
                fragment
                and destination.suffix == ".html"
                and fragment not in read(destination).ids
            ):
                errors.append(f"{name}: missing fragment {href}")
    return errors


def main() -> None:
    """Fail the Pages preview if rendered reader links are broken."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--subtree", required=True)
    parser.add_argument("--base-path", required=True)
    args = parser.parse_args()
    errors = audit(args.root, args.subtree, args.base_path)
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Rendered link audit passed: {args.subtree}")


class _Page(HTMLParser):
    def __init__(self) -> None:
        """Collect page IDs and content links without executing HTML."""
        super().__init__()
        self.ids: Counter[str] = Counter()
        self.links: list[str] = []
        self._content_depth = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        """Record anchors and links inside the generated content div."""
        values = dict(attrs)
        if identifier := values.get("id"):
            self.ids[identifier] += 1
        if tag == "div":
            if self._content_depth:
                self._content_depth += 1
            elif "content" in (values.get("class") or "").split():
                self._content_depth = 1
        if self._content_depth and tag == "a":
            if href := values.get("href"):
                self.links.append(href)

    def handle_endtag(self, tag: str) -> None:
        """Track the end of nested content divs."""
        if tag == "div" and self._content_depth:
            self._content_depth -= 1


if __name__ == "__main__":
    main()
